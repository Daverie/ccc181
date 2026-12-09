"""SQL queries for the queue, written with text() and named parameters."""
from sqlalchemy import text

from models import db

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
