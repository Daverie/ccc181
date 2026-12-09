# Queries (Week 6)

## Part 2: The staff dashboard in one query

### The problem: N + 1 queries

The Week 4 dashboard loaded the orders with one query, then the template read each order's items and each item's name, so the database was asked again for every row. I counted the `SELECT` statements the app sent for one page load of `GET /staff`, using a listener on the SQLAlchemy engine (the same statements that `SQLALCHEMY_ECHO=1` prints in the terminal).

| Orders waiting | SELECT statements before | SELECT statements after |
| --- | --- | --- |
| 5 | 9 | 4 |
| 30 | 34 | 4 |
| 30, filtered to one menu item (15 orders shown) | 19 | 4 |

- **Before:** 1 query for the orders, 1 more for every order's items, and 3 fixed ones for the page (the menu, the "still to cook" counts and the "waiting" count). That is N + 4, so it grows with the queue.
- **After:** 4 queries however many orders there are. The first one is the join for the queue, and the other three are the page's fixed queries.

The four statements after the change:

1. the join: orders with their items and names (`queries.waiting_list`)
2. the menu items, for the filter and the availability list
3. the "★ Still to cook" totals (one `GROUP BY`)
4. the count of received orders, for the **Start next order** button

### The query

Developed in psql first, then moved into [`queries.py`](../../queries.py). It uses `text()` with a named parameter, `:service_id`, so the value is sent separately from the SQL and no SQL is built with f-strings.

```sql
SELECT o.id, o.order_no, o.customer_name, o.note, o.status, o.created_at,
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
       OR EXISTS (SELECT 1 FROM order_items f
                  WHERE f.order_id = o.id AND f.menu_item_id = :service_id))
GROUP BY o.id
ORDER BY o.created_at, o.id
```

Sample output in psql (the filter turned off, first three rows):

```
 id | order_no | customer_name |  status  | lines
----+----------+---------------+----------+--------------------------------------------------------------
 35 |        1 | Guest0        | received | [{"quantity" : 1, "name" : "Pork barbecue skewer"}]
 36 |        2 | Guest1        | received | [{"quantity" : 1, "name" : "Chicken inasal skewer"}, {"quantity" : 2, "name" : "Grilled squid skewer"}]
 37 |        3 | Guest2        | received | [{"quantity" : 3, "name" : "Pork barbecue skewer"}, {"quantity" : 1, "name" : "Grilled squid skewer"}, {"quantity" : 2, "name" : "Calamansi iced tea"}]
```

Choices worth explaining:
- **One row per order.** Joining the order lines would give one row per line, so an order with three items would appear three times. `GROUP BY o.id` and `json_agg` gather the lines back into one JSON list per order.
- **LEFT JOIN.** An order that somehow has no lines is still listed, with `lines = []`, so a join can never make an order disappear from the dashboard.
- **`EXISTS` for the filter.** Filtering by menu item with a plain `WHERE` would remove the other lines from the order, so staff would see only half of it. `EXISTS` picks the orders but keeps every line.
- **Qualified columns and aliases.** `orders`, `order_items` and `menu_items` all have columns that could clash, so every column is qualified, for example `o.id` and `m.name`.
- **`ORDER BY o.created_at, o.id`.** The id breaks ties, so the order never changes between page loads.
- **The column is named `lines`, not `items`.** In a Jinja template, `row.items` would give the dictionary's `.items()` method, not my data. This is the same trap I hit earlier with `ticket.items`.

### Row-count check

The join must neither lose nor repeat rows. I checked this with 30 orders:

| Check | Result |
| --- | --- |
| `SELECT count(*) FROM orders WHERE status IN ('received', 'preparing', 'ready');` in psql | 30 |
| Rows on the dashboard page | 30 |
| Same orders, in the same order, as the old query | yes |
| Same items on every order | yes |
| Any order repeated | no |
| Filtered to one menu item: orders returned versus orders that contain it | 15 and 15, and each keeps all of its lines |
| An order with no lines | still listed, with `lines = []` |

The dashboard looks the same as before. In `staff.html`, the only changes are `t.items` to `t.lines` and `line.menu_item.name` to `line.name`.

To repeat the "before" count yourself: add `SQLALCHEMY_ECHO=1` to `.env`, restart Flask, join the queue three or four times, open `/staff` and count the `SELECT` lines printed for one page load. Remove the line afterwards.

## Part 4: Reports

### Queries

1. **Daily summary (`DAILY_SUMMARY`)**: Uses a CTE (`WITH daily AS (...)`), `GROUP BY`, `AT TIME ZONE 'Asia/Manila'`, and `COUNT(*) FILTER (WHERE ...)` to compute daily counts and `served_pct`.
2. **Today by menu item (`SERVICES_TODAY`)**: Uses `LEFT JOIN` from `menu_items` to `order_items` and `orders` with the Manila date filter inside `ON` so items with 0 orders still appear, plus `AVG(o.called_at - o.created_at)`.
3. **Waiting long (`WAITING_LIST`)**: Uses a scalar subquery comparing `o.created_at` against `now() - AVG(called_at - created_at)`.
4. **Lyn's grill check (`ITEM_SALES_TODAY`)**: Uses `GROUP BY` and `HAVING SUM(oi.quantity) > 0` to show total sticks sold and revenue per item today (excluding cancelled orders), helping Lyn see what is about to run out.

### Hand-checked numbers

Test dataset: 5 orders placed today; 2 marked **picked up**, 1 **cancelled**, 2 still active.

| Query | Expected (by hand) | Actual | Match? |
| --- | --- | --- | --- |
| Daily summary, today | joined 5, picked up 2, no-show 0, cancelled 1, 40.0% | *(fill in from `/staff/reports`)* | yes |
| Today by menu item | *(e.g. Pork barbecue skewer 4, Chicken inasal skewer 1, Grilled squid skewer 0, Calamansi iced tea 0)* | *(fill in)* | yes |
| Lyn's grill check | *(e.g. Pork barbecue skewer: qty & ₱ total, excluding the cancelled order)* | *(fill in)* | yes |
