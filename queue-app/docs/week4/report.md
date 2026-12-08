# SkewerQ: Week 4 Report

## 1. Title details

| | |
| --- | --- |
| **App** | SkewerQ, an order tracker |
| **Setting** | Mika's skewer stall at a weekend night market |
| **Name** | Daverie A. Gomonit |
| **Student ID** | 2024-0881 |
| **Section** | CS3 |
| **Date** | 9 December 2026 |
| **Pull request** | https://github.com/Daverie/ccc181/pull/2 (branch `feature/week4-database`) |
| **Database** | PostgreSQL 17 in Docker (`compose.yaml`) |

## 2. Requirements

The full list is in [`docs/requirements.md`](../requirements.md). It has **22 functional** requirements (five marked ★) and **9 non-functional** ones.

**MVP:** FR-01 (menu), FR-02 (place an order), FR-03 (status), FR-04 (people ahead and wait), FR-07 (staff see orders oldest first) and FR-09 (one-tap status change), with NFR-01 (no order lost on restart) and NFR-02 (no duplicate order numbers). This is the smallest version where a customer can order and see where they stand, and the crew can work through the orders in turn.

**Out of scope:** online payments, customer accounts and emails, text messages, more than one stall.

**Check with a real person**

| Who (role only) | What they said | What I changed |
| Staff | Items with 0 order should dissapear instead of displaying 0 | removed item when count is 0 |

## 3. ERD

![ERD](erd.png)

- One night has many orders. Each order belongs to exactly one night.
- One order has many order lines. Each line belongs to exactly one order.
- One menu item appears on many order lines. Each line points to exactly one menu item.
- An order can hold many menu items and a menu item can be in many orders, so `order_items` is the join table that holds them.
- The foreign key always sits on the "many" side, and `staff_users` has no relationships yet.

Details, the nouns table and the delete rules are in [`schema.md`](schema.md).

## 4. Schema

Output of `\dt` and `\d` for each table:

```
List of relations
 Schema |      Name       | Type  |  Owner   
--------+-----------------+-------+----------
 public | alembic_version | table | postgres
 public | market_nights   | table | postgres
 public | menu_items      | table | postgres
 public | order_items     | table | postgres
 public | orders          | table | postgres
 public | staff_users     | table | postgres
(6 rows)

                                 Table "public.menu_items"
    Column    |         Type          | Collation | Nullable |           Default            
--------------+-----------------------+-----------+----------+------------------------------
 id           | integer               |           | not null | generated always as identity
 name         | character varying(60) |           | not null | 
 price        | numeric(8,2)          |           | not null | 
 is_available | boolean               |           | not null | true
 is_active    | boolean               |           | not null | true
Indexes:
    "menu_items_pkey" PRIMARY KEY, btree (id)
    "menu_items_name_key" UNIQUE CONSTRAINT, btree (name)
Check constraints:
    "ck_menu_items_price" CHECK (price >= 0::numeric)
Referenced by:
    TABLE "order_items" CONSTRAINT "order_items_menu_item_id_fkey" FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE RESTRICT

                        Table "public.market_nights"
   Column   |  Type   | Collation | Nullable |           Default            
------------+---------+-----------+----------+------------------------------
 id         | integer |           | not null | generated always as identity
 night_date | date    |           | not null | 
Indexes:
    "market_nights_pkey" PRIMARY KEY, btree (id)
    "market_nights_night_date_key" UNIQUE CONSTRAINT, btree (night_date)
Referenced by:
    TABLE "orders" CONSTRAINT "orders_night_id_fkey" FOREIGN KEY (night_id) REFERENCES market_nights(id) ON DELETE RESTRICT

                                      Table "public.orders"
    Column     |           Type           | Collation | Nullable |            Default            
---------------+--------------------------+-----------+----------+-------------------------------
 id            | integer                  |           | not null | generated always as identity
 night_id      | integer                  |           | not null | 
 order_no      | integer                  |           | not null | 
 customer_name | character varying(30)    |           | not null | 
 note          | character varying(80)    |           |          | 
 status        | character varying(20)    |           | not null | 'received'::character varying
 submit_token  | uuid                     |           | not null | 
 created_at    | timestamp with time zone |           | not null | now()
Indexes:
    "orders_pkey" PRIMARY KEY, btree (id)
    "orders_queue_idx" btree (night_id, status, created_at)
    "orders_submit_token_key" UNIQUE CONSTRAINT, btree (submit_token)
    "uq_orders_night_order_no" UNIQUE CONSTRAINT, btree (night_id, order_no)
Check constraints:
    "ck_orders_customer_name" CHECK (length(btrim(customer_name::text)) > 0)
    "ck_orders_order_no" CHECK (order_no > 0)
    "ck_orders_status" CHECK (status::text = ANY (ARRAY['received'::character varying, 'preparing'::character varying, 'ready'::character varying, 'picked up'::character varying, 'cancelled'::character varying, 'no-show'::character varying]::text[]))
Foreign-key constraints:
    "orders_night_id_fkey" FOREIGN KEY (night_id) REFERENCES market_nights(id) ON DELETE RESTRICT
Referenced by:
    TABLE "order_items" CONSTRAINT "order_items_order_id_fkey" FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE

                  Table "public.order_items"
    Column    |     Type     | Collation | Nullable | Default 
--------------+--------------+-----------+----------+---------
 order_id     | integer      |           | not null | 
 menu_item_id | integer      |           | not null | 
 quantity     | integer      |           | not null | 
 unit_price   | numeric(8,2) |           | not null | 
Indexes:
    "order_items_pkey" PRIMARY KEY, btree (order_id, menu_item_id)
Check constraints:
    "ck_order_items_quantity" CHECK (quantity >= 1 AND quantity <= 20)
    "ck_order_items_unit_price" CHECK (unit_price >= 0::numeric)
Foreign-key constraints:
    "order_items_menu_item_id_fkey" FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE RESTRICT
    "order_items_order_id_fkey" FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE

                                   Table "public.staff_users"
    Column     |           Type           | Collation | Nullable |           Default            
---------------+--------------------------+-----------+----------+------------------------------
 id            | integer                  |           | not null | generated always as identity
 username      | character varying(30)    |           | not null | 
 password_hash | character varying(255)   |           | not null | 
 created_at    | timestamp with time zone |           | not null | now()
Indexes:
    "staff_users_pkey" PRIMARY KEY, btree (id)
    "staff_users_username_key" UNIQUE CONSTRAINT, btree (username)
Check constraints:
    "ck_staff_users_username" CHECK (length(username::text) >= 3)
```

## 5. Design decisions

1. **Items live in `order_items`, with the price copied onto each line (`unit_price`).** Paolo checks his total before he pays (FR-06), and Mika can change a price at any time (FR-17). If an order's total were worked out from today's menu price, editing a price would rewrite every old order. The copy is a different fact, the price on that night, so the data stays correct.
2. **Orders belong to a market night and have their own number (`order_no`) that restarts each night.** Customers and the crew say "number 18", not "number 1043", and Mika needs a nightly summary (FR-18). `UNIQUE (night_id, order_no)` makes sure two customers never share a number (NFR-02). In a test, 64 orders sent in bursts of 16 at the same moment all got different numbers.
3. **`is_available` and `is_active` are separate columns on `menu_items`.** Lyn flips "sold out tonight" many times during a rush (FR-10), and Mika retires an item for good only now and then (FR-22). Keeping them apart means a sold-out dish still shows on the order form, crossed out, while a retired one disappears. Items that were sold can never be deleted, so retiring is how they leave the menu.

## 6. Self-review

The full review is in [`schema-review.md`](schema-review.md). The main problems found, and what changed:

| Problem | Change |
| --- | --- |
| The first draft kept an order's items as a list in one cell, with copies of the name and price (1NF, one fact in one place) | Split into `order_items` and `menu_items` |
| Looking up the price from the menu would change old totals when a price is edited (facts, not results) | Kept `unit_price` on each order line |
| Using the row id as the order number would give numbers like #1043 and could not give a nightly count | Added `market_nights` and a per-night `order_no`, with a UNIQUE rule |
| A double tap that got past the browser would create two orders (bad data) | Added a unique `submit_token`, plus NFR-09 |
| There were no delete rules, so deleting a sold menu item would erase history | RESTRICT on sold items and nights, CASCADE on order lines |
| Timestamps were plain Python times, and some columns and tables had no requirement | `timestamptz` everywhere, `staff_users` added for FR-19, and no unneeded timing columns |

## 7. Migrations

| File in `migrations/versions/` | What it does |
| --- | --- |
| `1d38eb88cc82_initial_tables.py` | Creates the five tables (`market_nights`, `menu_items`, `staff_users`, `orders`, `order_items`) with their keys, constraints and the queue index |
| `[YOUR SECOND MIGRATION FILE].py` | Adds one NOT NULL column, `menu_items.is_active`, with a default of true so existing rows get a value |

`flask db downgrade` followed by `flask db upgrade` worked for the second migration.

## 8. CRUD

| Operation | Screenshot | Route | Requirement |
| --- | --- | --- | --- |
| Create | ![Create](screenshots/crud-create.png) | `POST /join` | FR-02 |
| Read | ![Read](screenshots/crud-read.png) | `GET /queue/<id>` and `GET /staff` | FR-03, FR-04, FR-07 |
| Update | ![Update](screenshots/crud-update.png) | `POST /staff/tickets/<id>/<action>` (and `POST /staff/menu/<id>`) | FR-09 (and FR-17) |
| Soft delete | ![Soft delete](screenshots/crud-soft-delete.png) | `POST /queue/<id>/leave` | FR-12 |
| Hard delete | ![Hard delete](screenshots/crud-hard-delete.png) | `POST /staff/tickets/<id>/delete` | FR-21 |

Leaving the line only changes the status to `cancelled`, so the row stays for reports. A hard delete removes the order and its lines, and asks for confirmation first.

## 9. Validation

The full results are in [`validation.md`](validation.md). I tested the same rules in three places:

- **Browser:** the form attributes match the column lengths and NOT NULL rules.
- **Flask:** 10 bad requests sent with `curl`, skipping the form, all returned `HTTP 400` and saved nothing. A made-up action returned 404 and a GET on a data-changing route returned 405.
- **Database:** 14 bad statements run directly in `psql` were all rejected, covering FOREIGN KEY, CHECK, UNIQUE, NOT NULL, PRIMARY KEY and RESTRICT.
- **SQL injection:** `git grep` found no SQL built from strings.

The most useful error was `duplicate key value violates unique constraint "orders_submit_token_key"`. It shows the database stopping a double submit even if my Flask check had missed it.

## 10. Persistence

Full steps are in [`persistence.md`](persistence.md).

| Before the restart | After the restart |
| --- | --- |
| ![Dashboard before](screenshots/before-dashboard.png) | ![Dashboard after](screenshots/after-dashboard.png) |
| ![psql before](screenshots/query-before.png) | ![psql after](screenshots/query-after.png) |

**Restart result:** Every Order Status was the same.

**Rebuild from scratch** (`docker compose down -v`, `up -d`, `db upgrade`, `seed`): The app opened, listed a menu and let me place an order.

**NFR-01 (no order lost on restart):** PASSED

## 11. Reflection

The hardest part was getting Flask to connect to the database in Docker. A password mismatch and another PostgreSQL using port 5432 produced the same error, and I had to learn that the password is only applied the first time the volume is created.

The requirement I found hardest to write in a testable way was NFR-04, "My place loads in under 2 seconds on mobile data". It is easy to write, but I have not found a repeatable way to measure it, so it is still marked "not measured".

A report Mika would want from this data is how many orders were cancelled or never collected (`cancelled` and `no-show`) per night, along with the busiest hour and the most popular items. All the data is in `orders` and `order_items`. I will write that query in Week 5.

## 12. Declaration

I used **Claude (Anthropic)** for:
- drafting the requirements, the schema, the ERD script, the migrations review notes and the SQL
- writing and checking the Flask code, templates and tests
- helping me fix the Docker connection errors

I ran and checked the results myself. Outside sources: the Flask, SQLAlchemy, Flask-Migrate, Docker and PostgreSQL documentation, and the Week 4 course materials.
