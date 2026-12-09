"""SQL queries for the queue, written with text() and named parameters."""
from sqlalchemy import text

from models import Order, OrderItem, db

# One row per active order, with its items gathered into a JSON list in the same query.
# LEFT JOINs keep an order even if it somehow has no lines, so no row is lost.
# The EXISTS filter keeps every line of an order that contains the chosen item.
WAITING_LIST = text("""
    SELECT o.id,
           o.order_no,
           o.customer_name,
           o.note,
           o.status,
           o.created_at,
           o.created_at < now() - (
               SELECT AVG(called_at - created_at)
               FROM orders
               WHERE called_at IS NOT NULL
           ) AS waiting_long,
           COALESCE(
               json_agg(json_build_object('quantity', oi.quantity, 'name', m.name) ORDER BY m.id)
                   FILTER (WHERE oi.order_id IS NOT NULL),
               CAST('[]' AS json)
           ) AS lines
    FROM orders o
    LEFT JOIN order_items oi ON oi.order_id = o.id
    LEFT JOIN menu_items m   ON m.id = oi.menu_item_id
    WHERE o.status IN ('received', 'preparing', 'ready')
      AND (CAST(:service_id AS integer) IS NULL
           OR EXISTS (SELECT 1
                      FROM order_items f
                      WHERE f.order_id = o.id AND f.menu_item_id = :service_id))
    GROUP BY o.id
    ORDER BY o.created_at, o.id
""")

# 4a. Daily summary (last 7 days)
DAILY_SUMMARY = text("""
    WITH daily AS (
        SELECT (created_at AT TIME ZONE 'Asia/Manila')::date AS day,
               COUNT(*)                                     AS joined,
               COUNT(*) FILTER (WHERE status = 'picked up') AS served,
               COUNT(*) FILTER (WHERE status = 'no-show')   AS no_show,
               COUNT(*) FILTER (WHERE status = 'cancelled') AS left_queue
        FROM orders
        GROUP BY 1
    )
    SELECT day, joined, served, no_show, left_queue,
           ROUND(100.0 * served / joined, 1) AS served_pct
    FROM daily
    ORDER BY day DESC
    LIMIT 7
""")


def daily_summary():
    """Last 7 days of order counts and completion percentage."""
    return db.session.execute(DAILY_SUMMARY).mappings().all()


# 4b. Today by menu item (LEFT JOIN keeps items with 0 orders today)
SERVICES_TODAY = text("""
    SELECT m.name,
           COUNT(DISTINCT o.id) AS tickets,
           AVG(o.called_at - o.created_at) AS avg_wait
    FROM menu_items m
    LEFT JOIN order_items oi ON oi.menu_item_id = m.id
    LEFT JOIN orders o
           ON o.id = oi.order_id
          AND (o.created_at AT TIME ZONE 'Asia/Manila')::date
              = (now() AT TIME ZONE 'Asia/Manila')::date
    GROUP BY m.id, m.name
    ORDER BY tickets DESC, m.name
""")


def services_today():
    """Today's order count and average wait per menu item, including items with 0 orders."""
    return db.session.execute(SERVICES_TODAY).mappings().all()


# Lyn's report: today's skewer volume & revenue per item (helps her spot what will run out)
ITEM_SALES_TODAY = text("""
    SELECT m.name,
           SUM(oi.quantity) AS qty_sold,
           SUM(oi.quantity * oi.unit_price) AS revenue
    FROM menu_items m
    JOIN order_items oi ON oi.menu_item_id = m.id
    JOIN orders o ON o.id = oi.order_id
    WHERE (o.created_at AT TIME ZONE 'Asia/Manila')::date
          = (now() AT TIME ZONE 'Asia/Manila')::date
      AND o.status != 'cancelled'
    GROUP BY m.id, m.name
    HAVING SUM(oi.quantity) > 0
    ORDER BY qty_sold DESC, m.name
""")


def item_sales_today():
    """Quantity and revenue sold today per menu item (excluding cancelled orders)."""
    return db.session.execute(ITEM_SALES_TODAY).mappings().all()


def waiting_list(service_id=None):
    """Every active order with its items, oldest first. Pass a menu item id to filter."""
    return db.session.execute(WAITING_LIST, {"service_id": service_id}).mappings().all()

POSITION = text("""
    WITH line AS (
        SELECT id,
               ROW_NUMBER() OVER (PARTITION BY night_id ORDER BY created_at, id) AS position,
               COUNT(*)     OVER (PARTITION BY night_id)                         AS in_line
        FROM orders
        WHERE status IN ('received', 'preparing')
    )
    SELECT position, in_line FROM line WHERE id = :ticket_id
""")


def queue_position(ticket_id):
    """Return (position, in_line) for an active order, or (None, None) if it is ready or finished."""
    row = db.session.execute(POSITION, {"ticket_id": ticket_id}).first()
    return (row.position, row.in_line) if row else (None, None)

def call_next(service_id=None):
    """Start preparing the oldest received order (optionally containing service_id)."""
    stmt = (
        db.select(Order)
        .where(Order.status == "received")
        .order_by(Order.created_at, Order.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    if service_id is not None:
        stmt = stmt.where(Order.items.any(OrderItem.menu_item_id == service_id))

    order = db.session.scalar(stmt)
    if order is None:
        return None

    order.status = "preparing"
    order.called_at = db.func.now()
    db.session.commit()
    return order
