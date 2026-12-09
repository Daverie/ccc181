# SkewerQ Week 6 plan: questions and API

Setting: Mika's skewer stall at a weekend night market. People who wait: Paolo. People who serve: Lyn (see [`personas.md`](../week3/personas.md)). Requirement IDs are in [`requirements.md`](../requirements.md).

## 1a. The questions my app asks

| Question | Who asks | Requirement | Kind of query |
| --- | --- | --- | --- |
| Who is waiting, with their name and what they ordered? | Staff (Lyn) | FR-07 (also FR-08) | JOIN of three tables (`orders`, `order_items`, `menu_items`) |
| What number am I in line, out of how many orders waiting? | Person waiting (Paolo) | FR-04 | Window function (`ROW_NUMBER` and `COUNT` over the waiting orders, ordered by `created_at`) |
| How many orders were placed, picked up, cancelled or never collected each night? | Staff (Lyn), and the owner (Mika) | FR-18 | Aggregate with `FILTER`, in a CTE |
| Which menu items were ordered tonight, including ones nobody ordered? | Staff (Lyn) | FR-14 (also FR-18) | `LEFT JOIN` with `GROUP BY` |
| Which waiting orders have waited longer than the average waiting order? | Staff (Lyn) | FR-07 | Scalar subquery |
| What was the busiest hour of the night? | Owner (Mika) | FR-18 | Aggregate with `GROUP BY` on the hour |

The staff report Lyn wants from Week 4 is the third row: how many orders were cancelled (`cancelled`) or never collected (`no-show`) before being picked up, per night. All of the data is already in `orders` and `order_items`.

## 1b. My API endpoints

Rules: plural nouns, the action in the HTTP method, and every path starts with `/api/v1`. The first endpoint list is for people reading the menu, and the rest is for orders and reports.

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| `GET /api/v1/menu-items` | List the menu items that are on the menu, with price and whether sold out | 200 | | FR-01 |
| `POST /api/v1/menu-items` | Add a menu item | 201 | 400, 409, 422 | FR-17 |
| `PATCH /api/v1/menu-items/{id}` | Rename, change the price, mark sold out, or switch an item off the menu | 200 | 404, 409, 422 | FR-10, FR-17, FR-22 |
| `GET /api/v1/orders?status=received,preparing&page=1&per_page=20` | List orders, oldest first, filtered and paged, with their items | 200 | 400 | FR-07, FR-08 |
| `POST /api/v1/orders` | Place an order (name, items, special request, form token) | 201 | 400, 422 | FR-02 |
| `GET /api/v1/orders/{id}` | One order with its items, total, and its position in line | 200 | 404 | FR-03, FR-04, FR-06 |
| `PATCH /api/v1/orders/{id}` | Change the status (start, ready, picked up, no-show, cancel, leave the line) | 200 | 404, 409, 422 | FR-09, FR-11, FR-12, FR-15 |
| `DELETE /api/v1/orders/{id}` | Remove a mistaken order | 204 | 404 | FR-21 |
| `POST /api/v1/orders/start-next` | Start the oldest order that is still received | 200 | 404 | FR-09 |
| `GET /api/v1/nights` | List the market nights, with how many orders each had | 200 | | FR-18 |
| `GET /api/v1/nights/{date}/summary` | The report for one night: orders placed, picked up, cancelled and no-show, the busiest hour, and how many of each item were ordered | 200 | 404, 422 | FR-18, FR-14 |

My setting's own resources are the **menu items** (the sold-out and switched-off flags, FR-10 and FR-22) and the **market nights** (the nightly report, FR-18). The menu items have a list endpoint and endpoints that change data, and the nights have a list and a report.

## Conventions

- **Status codes:**
  - `400` means the request itself is malformed (bad JSON, bad query string such as `page=abc`).
  - `422` means the data is understood but breaks a rule (blank name, quantity above 20, sold-out item).
  - `409` means a clash with the current state (a duplicate menu item name, or a status change that is not allowed from the order's current status).
  - `404` means that order, item or night does not exist.
- **Errors** come back as JSON: `{"error": "short message", "fields": {"name": "Enter your name."}}`.
- **Lists** take `page` and `per_page` (default 20, at most 100) and return the items plus a total count.
- **Order numbers:** responses show both `id` (the database key, used in paths) and `order_no` (the short number customers see).
- **Same rules as the web pages:** the API uses the same validation, the same database constraints and the same form token as the HTML routes, so there is one set of rules.

## Tests I will write from this plan

Every row in the endpoint table gets at least one test for its success code and one for each error code listed. Every row in the questions table gets a test with a small set of known orders and the exact answer I expect.
