# SkewerQ — Initial Presentation & Demo Plan (7 Minutes)

- **Initial Presentation (Wednesday, December 2):** 7 minutes covering the web app, PostgreSQL database, and REST API (`docs/api.md` + Postman test suite).
- **Final Demonstration (Wednesday, December 16):** 9–10 minutes total — the 7-minute core demo below plus **2–3 minutes** demonstrating the Flutter mobile client consuming `/api/v1` (browsing menu items, placing an order, polling live queue position, and showing fixes applied from December 2 feedback).

## 7-Minute Presentation Schedule

| Time | Part | What you will show |
| --- | --- | --- |
| **1 min** | **Problem** | **Setting:** Night-market skewer stall (**SkewerQ**). **Personas:** Walk-up customers waiting in a crowded market aisle and grill/counter staff managing multi-item orders. **Problem:** Paper stubs and shouted order numbers cause lost orders, crowding at the stall, and no wait-time visibility. **MVP:** Phone-friendly ordering, live queue tracking (`My place`), staff board with atomic `Call Next`, nightly reports, and a JSON REST API. |
| **2 min** | **User flow** | Open `/join` in browser DevTools phone-width view (`390×844`), place a multi-skewer order, and show the live **My place** status screen (`received`, queue position, items, total). Switch to the staff queue view, click **Call next** (`received` → `preparing`), mark it `ready`, and complete handoff (`picked up`) while showing the customer view update. |
| **1 min** | **Data** | Show the 4-table ERD (`market_nights`, `menu_items`, `orders`, `order_items`), run `SELECT id, order_no, customer_name, status, created_at FROM orders ORDER BY id DESC LIMIT 5;` in `psql` to show live rows and timezone-aware timestamps, and open the **Reports** page showing nightly sales and menu item breakdowns. |
| **2 min** | **API** | Open Postman and run the **SkewerQ** collection (22 requests, 41 passing assertions) in the Collection Runner. Then send one live failing request (`PATCH /api/v1/tickets/<id>` jumping from `preparing` directly to `picked up`) to demonstrate the standardized JSON `409 Conflict` error envelope. |
| **1 min** | **Code** | Walk through `call_next()` in `queries.py` (showing `FOR UPDATE SKIP LOCKED` with `ORDER BY created_at, id LIMIT 1`) and how both the web route and `POST /api/v1/services/<id>/call-next` share that exact function and `NEXT` state machine. |

---

## Failure Plan (Backup Readiness)

1. **Pre-demo startup (10 minutes before presenting):**
   - Start PostgreSQL container (`docker compose up -d`), run `flask --app app db upgrade` and `flask --app app seed`, and verify `flask --app app run --debug` is serving `http://127.0.0.1:5000`.
   - Ensure `menu_items` #1 has `is_available = true` so the Postman Collection Runner runs cleanly from top to bottom.
2. **Offline / crash fallback:**
   - Keep `docs/week6/screenshots/` open in an image viewer (mobile join flow, staff board, `psql` output, Reports page, `EXPLAIN ANALYZE` plans, and the passing Postman Collection Runner summary) so every checkpoint can be walked through without delay if Docker, PostgreSQL, or localhost has an issue.

---

## Prepared Q&A Answers

- **Data — Why these tables and keys? What happens on delete?**
  - `market_nights` resets `order_no` (`1, 2, 3...`) cleanly every night via a `(night_id, order_no)` unique constraint. `menu_items` stores the stall's catalog and prices. `orders` holds customer and queue state, and `order_items` is a join table with a composite primary key `(order_id, menu_item_id)` plus `unit_price` snapshotted at order time so later price edits never alter past totals.
  - Deleting an `Order` cascades to its `order_items` (`ON DELETE CASCADE`) so no orphan line items remain. `order_items.menu_item_id` uses `ON DELETE RESTRICT` so historical orders cannot lose their menu reference; instead, retired items are soft-disabled with `is_active = false`.

- **Queries — Walk me through this join. Where is your index used?**
  - To calculate order totals and item popularity, `orders` joins `order_items` on `orders.id = order_items.order_id`, which then joins `menu_items` on `order_items.menu_item_id = menu_items.id` and groups by item or order.
  - Our partial composite index `ix_orders_active_queue` on `orders (created_at, id) WHERE status IN ('received', 'preparing', 'ready')` indexes only active queue rows. On 200,000 rows, PostgreSQL uses a `Bitmap Index Scan` on `ix_orders_active_queue` to skip ~197,000 finished orders and sort only the ~2,900 active rows, cutting query time from **50.879 ms** to **4.982 ms** (>10× faster).

- **Concurrency — What if two users do this at the same moment?**
  - **Two staff clicking "Call next" simultaneously:** `call_next()` selects the oldest `received` order using `.with_for_update(skip_locked=True)`. PostgreSQL locks the first matching row for Staff A; Staff B's query immediately skips that locked row and claims the next waiting order instead of double-calling the same customer.
  - **Two customers ordering simultaneously:** `create_ticket()` locks tonight's `MarketNight` row (`with_for_update()`) before computing `MAX(order_no) + 1`, guaranteeing two concurrent orders never collide on the same nightly order number.

- **API design — Why this status code? Why PATCH and not PUT?**
  - `201 Created` (with a `Location` header) confirms a new order or menu item was created; `400 Bad Request` means unreadable JSON or an unknown query filter; `422 Unprocessable Entity` means valid JSON failed field validation (returned per field in `errors`); `409 Conflict` means the request contradicts current state (such as skipping `ready` when moving from `preparing` to `picked up`, or calling next on an empty queue).
  - We use `PATCH` because clients send a partial update—only `{"status": "preparing"}` on an order or `{"is_available": false}` on a menu item—rather than replacing the entire resource representation, which is what `PUT` requires.

- **Validation — What stops bad data if someone skips your form?**
  - All validation lives on the server in `api.py` (`validate_ticket`, `validate_menu_item`, and the `NEXT` transition dictionary) as well as PostgreSQL `NOT NULL`, `UNIQUE`, and foreign-key constraints. Even if someone bypasses the HTML form with Postman or `curl` and sends negative quantities, sold-out item IDs, or illegal status jumps, the API rejects it with `422` or `409` before touching the database.

- **Process — Show the issue, branch and pull request for this feature.**
  - All Week 6 work was tracked under our GitHub issue for the PostgreSQL migration, concurrency/indexing, and REST API v1, developed on the `feature/week6-api` branch, and opened as a Pull Request into `main` with `docs/api.md`, `docs/week6/skewerq.postman_collection.json`, and `docs/week6/report.md` attached.