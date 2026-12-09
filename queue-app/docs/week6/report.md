# SkewerQ — Week 6 Database & REST API Report

## 1. Title details

- **App Name:** SkewerQ
- **Setting:** Night-market skewer & street-food stall queue and order management system
- **Full Name:** [Your Full Name]
- **Student ID:** [Your Student ID]
- **Section:** [Your Section]
- **Date:** December 9, 2026
- **Pull Request:** [Link to your `feature/week6-api` Pull Request]

---

## 2. Plan

SkewerQ replaces paper order stubs at a night-market skewer stall with a shared queue system backed by PostgreSQL and Flask. Customers join the queue from their phones (`/join`), track real-time order progress (`received` → `preparing` → `ready` → `picked up`), and see their exact position in line, while stall staff process orders in arrival order without double-calling tickets and track nightly revenue on the Reports page.

- Project Plan: [`plan.md`](../../plan.md)
- REST API v1 Reference: [`docs/api.md`](../api.md)

---

## 3. Queries

### 3.1 Multi-table Join (Order Details & Line-Item Totals)

- **Requirement served:** Displays each order's itemized skewers, quantities, unit prices, and computed order total on the customer status page, staff queue board, and API responses.
- **SQL:**
  ```sql
  SELECT o.id, o.order_no, o.customer_name, o.status,
         m.name AS item_name, oi.quantity, oi.unit_price,
         (oi.quantity * oi.unit_price) AS line_total
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.id
  JOIN menu_items m ON m.id = oi.menu_item_id
  WHERE o.id = :order_id;
  ```
- **Screenshot:**

  ![Order details join](screenshots/query-join.png)

### 3.2 Window Function (Live Queue Position)

- **Requirement served:** Computes an active order's 1-based position ahead of other unfinished orders (`received`, `preparing`, `ready`) ordered by `(created_at, id)` for the customer **My place** view and `ticket_json()`.
- **SQL:**
  ```sql
  WITH ranked AS (
      SELECT id,
             ROW_NUMBER() OVER (ORDER BY created_at, id) AS position,
             COUNT(*) OVER () AS in_line
      FROM orders
      WHERE status IN ('received', 'preparing', 'ready')
  )
  SELECT position, in_line
  FROM ranked
  WHERE id = :order_id;
  ```
- **Screenshot:**

  ![Queue position window function](screenshots/query-window.png)

### 3.3 Report 1 — Orders & Revenue by Status

- **Requirement served:** Gives stall operators an operational breakdown of order counts and gross revenue grouped by status (`received`, `preparing`, `ready`, `picked up`, `cancelled`, `no-show`).
- **SQL:**
  ```sql
  SELECT o.status,
         COUNT(DISTINCT o.id) AS order_count,
         COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_revenue
  FROM orders o
  LEFT JOIN order_items oi ON oi.order_id = o.id
  GROUP BY o.status
  ORDER BY order_count DESC;
  ```
- **Screenshot:**

  ![Report 1 status summary](screenshots/report-status.png)

### 3.4 Report 2 — Top-Selling Menu Items

- **Requirement served:** Ranks menu items by total sticks sold and revenue generated across non-cancelled orders so the stall knows which skewers to prep more of.
- **SQL:**
  ```sql
  SELECT m.id, m.name,
         COALESCE(SUM(oi.quantity), 0) AS sticks_sold,
         COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS item_revenue
  FROM menu_items m
  LEFT JOIN order_items oi ON oi.menu_item_id = m.id
  LEFT JOIN orders o ON o.id = oi.order_id AND o.status NOT IN ('cancelled', 'no-show')
  GROUP BY m.id, m.name
  ORDER BY sticks_sold DESC, m.name;
  ```
- **Screenshot:**

  ![Report 2 menu item sales](screenshots/report-items.png)

### 3.5 Subquery — Orders Above Average Basket Size

- **Requirement served:** Identifies large group orders whose total value exceeds the stall's average order total so grill staff can prioritize multi-rack batches.
- **SQL:**
  ```sql
  SELECT o.id, o.order_no, o.customer_name,
         SUM(oi.quantity * oi.unit_price) AS order_total
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.id
  GROUP BY o.id, o.order_no, o.customer_name
  HAVING SUM(oi.quantity * oi.unit_price) > (
      SELECT AVG(sub.total)
      FROM (
          SELECT SUM(quantity * unit_price) AS total
          FROM order_items
          GROUP BY order_id
      ) sub
  )
  ORDER BY order_total DESC;
  ```
- **Screenshot:**

  ![Subquery above average orders](screenshots/query-subquery.png)

### 3.6 Persona Report — Stall Prep & Rush-Hour Throughput

- **Requirement served:** Helps the grill lead track average wait time from order placement (`created_at`) to grill start (`called_at`) and peak hourly volume during night-market rush hours.
- **SQL:**
  ```sql
  SELECT DATE_TRUNC('hour', created_at) AS hour_slot,
         COUNT(*) AS orders_placed,
         ROUND(AVG(EXTRACT(EPOCH FROM (called_at - created_at)) / 60.0)::numeric, 1) AS avg_wait_mins
  FROM orders
  WHERE called_at IS NOT NULL
  GROUP BY hour_slot
  ORDER BY hour_slot DESC;
  ```
- **Screenshot:**

  ![Persona prep throughput report](screenshots/report-persona.png)

---

## 4. Correctness

| Case | Scenario | Expected Result | Actual Result | Pass? |
| --- | --- | --- | --- | --- |
| 1 | Empty queue (`0` active orders) | Reports show `0` orders / `₱0.00` without division-by-zero errors; `call_next` returns `None` (`409` via API). | Returned `0` counts, `₱0.00` totals, and `409 Conflict` (`No orders are waiting for this menu item.`). | Pass |
| 2 | Finished order (`picked up`, `cancelled`, `no-show`) | Excluded from active queue count; `queue_position()` returns `(None, in_line)`. | Finished orders disappeared from active board and returned `position: null` while remaining in Reports. | Pass |
| 3 | Tied `created_at` timestamps | Tie-broken deterministically by ascending `id` (`ORDER BY created_at, id`). | Lower `id` consistently appeared first in both `queue_position()` and `call_next()`. | Pass |
| 4 | Multi-item order totals | `SUM(quantity * unit_price)` matches sum of individual line items even if `menu_items.price` later changes. | Snapshotted `unit_price` preserved historical order totals accurately. | Pass |
| 5 | Disallowed status transition (`preparing` → `picked up`) | Rejected by server state machine with `409 Conflict`. | Returned `409` (`Cannot go from 'preparing' to 'picked up'.`) and left DB status unchanged. | Pass |

---

## 5. Concurrency

- **The race in SkewerQ:** During peak night-market rush, two staff members working the counter and grill can tap **Call next** at the exact same moment, or two customers can submit orders at the same millisecond. Without row-level locking, both staff members would read the same oldest `received` order and call the same customer twice (or two concurrent orders could collide on the same nightly `order_no`).
- **How we solved it:**
  - `call_next()` queries the oldest `received` order with `SELECT ... FOR UPDATE SKIP LOCKED` (`with_for_update(skip_locked=True)`). PostgreSQL locks the selected row for the first transaction; the second concurrent transaction immediately skips the locked row and claims the next waiting order.
  - `create_ticket()` locks tonight's `MarketNight` row (`with_for_update()`) before computing `MAX(order_no) + 1`, serializing nightly ticket numbering per market night.
- **Two-terminal verification:** In Terminal 1, we started a transaction (`BEGIN;`) and ran `SELECT id, order_no, status FROM orders WHERE status = 'received' ORDER BY created_at, id LIMIT 1 FOR UPDATE SKIP LOCKED;`, locking Order #1. In Terminal 2, running the exact same query immediately returned Order #2 without blocking or duplicating Order #1. Committing Terminal 1 released the lock cleanly.

  ![Two-terminal concurrency test](screenshots/concurrency-test.png)

---

## 6. Performance

We seeded **200,000 orders** (~98.5% finished, ~2,918 active) and ran `EXPLAIN ANALYZE` on the active queue query (`WHERE status IN ('received', 'preparing', 'ready') ORDER BY created_at, id`).

### Before adding indexes (`50.879 ms`)

```text
Gather Merge  (cost=5358.37..5560.42 rows=1757 width=36) (actual time=44.986..50.538 rows=2918 loops=1)
   Workers Planned: 1
   Workers Launched: 1
   ->  Sort  (cost=4358.36..4362.75 rows=1757 width=36) (actual time=40.502..40.719 rows=1459 loops=2)
         Sort Key: created_at, id
         Sort Method: quicksort  Memory: 148kB
         Worker 0:  Sort Method: quicksort  Memory: 108kB
         ->  Parallel Seq Scan on orders  (cost=0.00..4263.66 rows=1757 width=36) (actual time=0.036..38.768 rows=1459 loops=2)
               Filter: ((status)::text = ANY ('{received,preparing,ready}'::text[]))
               Rows Removed by Filter: 98542
 Planning Time: 0.619 ms
 Execution Time: 50.879 ms
```

### After adding `ix_orders_active_queue` (`4.982 ms`)

```text
Sort  (cost=3056.82..3064.28 rows=2987 width=36) (actual time=4.623..4.823 rows=2918 loops=1)
   Sort Key: created_at, id
   Sort Method: quicksort  Memory: 256kB
   ->  Bitmap Heap Scan on orders  (cost=71.62..2884.40 rows=2987 width=36) (actual time=0.618..3.625 rows=2918 loops=1)
         Recheck Cond: ((status)::text = ANY ('{received,preparing,ready}'::text[]))
         Heap Blocks: exact=1752
         ->  Bitmap Index Scan on ix_orders_active_queue  (cost=0.00..70.87 rows=2987 width=0) (actual time=0.352..0.353 rows=2918 loops=1)
 Planning Time: 0.781 ms
 Execution Time: 4.982 ms
```

### What changed

Before indexing, PostgreSQL performed a `Parallel Seq Scan` across all 200,000 rows in `orders`, discarded 197,084 historical rows, and sorted the remaining 2,918 active rows in **50.879 ms**. Adding the partial composite index `ix_orders_active_queue` on `(created_at, id) WHERE status IN ('received', 'preparing', 'ready')` allowed PostgreSQL to locate only the 2,918 active rows via a `Bitmap Index Scan` in `0.35 ms` and sort only those matches in memory, reducing total execution time to **4.982 ms** (more than **10× faster**).

---

## 7. API

Full documentation with request/response examples is in [`docs/api.md`](../api.md).

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/v1/services` | List active menu items available to order |
| `GET` | `/api/v1/tickets` | List orders filtered by status and paginated |
| `GET` | `/api/v1/tickets/<id>` | Get a single order with line items and queue position |
| `POST` | `/api/v1/tickets` | Place a new order into tonight's queue (`201` + `Location`) |
| `PATCH` | `/api/v1/tickets/<id>` | Transition an order to its next allowed status (`409` on invalid jump) |
| `DELETE` | `/api/v1/tickets/<id>` | Permanently delete an order (`204 No Content`) |
| `POST` | `/api/v1/services/<id>/call-next` | Atomically claim the oldest `received` order containing menu item `<id>` |
| `GET` | `/api/v1/menu-items` | List all menu items (active and inactive) |
| `GET` | `/api/v1/menu-items/<id>` | Get a single menu item |
| `POST` | `/api/v1/menu-items` | Create a new menu item (`201` + `Location`) |
| `PATCH` | `/api/v1/menu-items/<id>` | Partially update a menu item (price, availability, active flag) |

### Success & Error Response Screenshots

![API 201 Created response](screenshots/api-success.png)

![API 409 / 422 JSON error response](screenshots/api-error.png)

---

## 8. Tests

All **22 requests (41 assertions)** in [`docs/week6/skewerq.postman_collection.json`](skewerq.postman_collection.json) pass end-to-end in Postman's Collection Runner, covering happy paths (`200`, `201`, `204`) and error cases (`400`, `404`, `405`, `409`, `422`).

![Postman Collection Runner passing results](screenshots/postman-runner.png)

---

## 9. Reflection

- **What was hardest:** Designing and verifying the API error-handling boundary and multi-item order validation. Because `OrderItem` has a composite primary key `(order_id, menu_item_id)` and orders can contain multiple skewers, `validate_ticket` had to check duplicate item IDs, sold-out flags (`is_available`), and quantity bounds in one pass while ensuring Flask's HTML `404.html` error page never leaked into `/api/v1/*` JSON responses.
- **One change before building the Flutter app:** Add a lightweight summary endpoint (or include `estimated_wait_minutes` directly in `ticket_json()`) and compute queue positions in `GET /api/v1/tickets` using a single SQL window query instead of calling `queue_position(t.id)` once per item in the list, eliminating the N+1 query when the Flutter app polls active orders.

---

## 10. Declaration

- **AI Tools Used:** Gemini (used as a coding and debugging assistant to adapt the PostgreSQL migrations, `FOR UPDATE SKIP LOCKED` query pattern, partial index `EXPLAIN ANALYZE` diagnostics, REST API blueprint/error handlers, API documentation, and Postman test scripts to SkewerQ's schema). All code, database migrations, queries, and tests were reviewed, run, and verified locally.