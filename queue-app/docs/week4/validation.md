# Validation in three layers (Week 4, Part 10)

The same rules live in three places:
- **Browser:** quick feedback for honest users. Anyone can skip it.
- **Flask:** the real gatekeeper, because it checks every request, even one sent without the form.
- **Database:** the last line of defence against any bug in my code.

I ran the Flask tests with `curl` against the running app, and the database tests directly in `psql`, against PostgreSQL 16. After every bad request I counted the rows in `orders` and the count did not change (it stayed at 0).

## 10a. Browser: attributes match the columns

| Field | Column | Attributes in the form |
| --- | --- | --- |
| Your name | `orders.customer_name varchar(30) NOT NULL` | `required`, `maxlength="30"` |
| Special requests | `orders.note varchar(80)`, may be empty | `maxlength="80"`, no `required` |
| Quantity | `order_items.quantity`, 1 to 20 (0 means "not ordered") | `type="number"`, `min="0"`, `max="20"` |
| Menu item name | `menu_items.name varchar(60) NOT NULL` | `required`, `maxlength="60"` |
| Menu item price | `menu_items.price numeric(8,2) NOT NULL`, 0 or more | `required`, `type="number"`, `min="0"`, `max="999999.99"`, `step="0.01"` |

The only change this part needed was adding `max="999999.99"` to the price fields, to match `numeric(8,2)`.

## 10b. Flask: skipping the browser on purpose

Every request below was sent with `curl -X POST http://127.0.0.1:5000/join ...`. On Windows PowerShell, type `curl.exe`.

| Rule | Layer | How I tested it | What happened |
| --- | --- | --- | --- |
| The request must come from our form (it needs a form token) | Flask | `curl` with `name=Ana` and `qty_1=1`, and no `submit_token` | `HTTP 400`, nothing saved |
| The token must be a real UUID | Flask | `submit_token=hello` | `HTTP 400`, nothing saved |
| Name is required | Flask | `name=` (empty) and `qty_1=abc` | `HTTP 400`, nothing saved |
| Name is at most 30 characters | Flask | A name of 200 `A` characters | `HTTP 400`, nothing saved |
| Special request is at most 80 characters | Flask | A note of 200 `n` characters | `HTTP 400`, nothing saved |
| Quantity is at most 20 | Flask | `qty_1=999` | `HTTP 400`, nothing saved |
| Quantity cannot be negative | Flask | `qty_1=-3` | `HTTP 400`, nothing saved |
| At least one item must be chosen | Flask | `name=Ana` with no quantities | `HTTP 400`, nothing saved |
| A sold-out item cannot be ordered | Flask | `qty_3=1` after marking item 3 sold out | `HTTP 400`, nothing saved |
| An item switched off the menu cannot be ordered | Flask | `qty_4=1` after setting item 4 inactive | `HTTP 400`, nothing saved |
| The same form sent twice makes one order | Flask | A valid order, then the identical request again | First: `HTTP 302` to `/queue/107`. Second: `HTTP 302` to the same `/queue/107`. One row in `orders` |
| A made-up staff action or a missing order is refused | Flask | `POST /staff/tickets/1/explode` and `POST /staff/tickets/99999/start` | `HTTP 404` both times |
| Data-changing routes only accept POST | Flask | `GET /staff/start-next` | `HTTP 405` |

One fix came out of this: a request with no token used to redirect with a 302. It now returns `400` and a fresh form, which is the more honest answer for a request that did not come from the form.

## 10c. Database: skipping Flask on purpose

Run in `psql`, with an existing night (`id 3`) and order (`id 107`). Each statement was rejected, and the exact message PostgreSQL gave is shown.

| Rule | Layer | How I tested it | What happened |
| --- | --- | --- | --- |
| An order needs a real night | Database, FOREIGN KEY | `INSERT INTO orders (night_id, order_no, customer_name, submit_token) VALUES (999, 1, 'X', gen_random_uuid());` | `ERROR:  insert or update on table "orders" violates foreign key constraint "orders_night_id_fkey"` and `DETAIL:  Key (night_id)=(999) is not present in table "market_nights".` |
| An order line needs a real menu item | Database, FOREIGN KEY | `INSERT INTO order_items VALUES (107, 999, 1, 25);` | `ERROR:  insert or update on table "order_items" violates foreign key constraint "order_items_menu_item_id_fkey"` |
| Status must be one of the six allowed values | Database, CHECK | `UPDATE orders SET status = 'lost' WHERE id = 107;` | `ERROR:  new row for relation "orders" violates check constraint "ck_orders_status"` |
| Customer name cannot be blank | Database, CHECK | `INSERT INTO orders (...) VALUES (3, 50, '   ', gen_random_uuid());` | `ERROR:  new row for relation "orders" violates check constraint "ck_orders_customer_name"` |
| Quantity must be 1 to 20 | Database, CHECK | `INSERT INTO order_items VALUES (107, 2, 0, 30);` | `ERROR:  new row for relation "order_items" violates check constraint "ck_order_items_quantity"` |
| Price cannot be negative | Database, CHECK | `INSERT INTO menu_items (name, price) VALUES ('Test', -1);` | `ERROR:  new row for relation "menu_items" violates check constraint "ck_menu_items_price"` |
| Staff username has at least 3 characters | Database, CHECK | `INSERT INTO staff_users (username, password_hash) VALUES ('ab', 'x');` | `ERROR:  new row for relation "staff_users" violates check constraint "ck_staff_users_username"` |
| Each menu item name is used once | Database, UNIQUE | `INSERT INTO menu_items (name, price) VALUES ('Calamansi iced tea', 40);` | `ERROR:  duplicate key value violates unique constraint "menu_items_name_key"` and `DETAIL:  Key (name)=(Calamansi iced tea) already exists.` |
| No two orders share a number on one night | Database, UNIQUE | Insert a second order with night 3 and order number 1 | `ERROR:  duplicate key value violates unique constraint "uq_orders_night_order_no"` and `DETAIL:  Key (night_id, order_no)=(3, 1) already exists.` |
| The same form cannot make two orders | Database, UNIQUE | Insert a second order with the same `submit_token` | `ERROR:  duplicate key value violates unique constraint "orders_submit_token_key"` |
| An order must have a customer name | Database, NOT NULL | `INSERT INTO orders (...) VALUES (3, 51, NULL, gen_random_uuid());` | `ERROR:  null value in column "customer_name" of relation "orders" violates not-null constraint` |
| The same item cannot appear twice on one order | Database, PRIMARY KEY | `INSERT INTO order_items VALUES (107, 1, 1, 25);` | `ERROR:  duplicate key value violates unique constraint "order_items_pkey"` and `DETAIL:  Key (order_id, menu_item_id)=(107, 1) already exists.` |
| A menu item that was sold cannot be deleted | Database, RESTRICT | `DELETE FROM menu_items WHERE id = 1;` | `ERROR:  update or delete on table "menu_items" violates foreign key constraint "order_items_menu_item_id_fkey" on table "order_items"` and `DETAIL:  Key (id)=(1) is still referenced from table "order_items".` |
| A night with orders cannot be deleted | Database, RESTRICT | `DELETE FROM market_nights WHERE id = 3;` | `ERROR:  update or delete on table "market_nights" violates foreign key constraint "orders_night_id_fkey" on table "orders"` |

A good row, to see the defaults the database fills in:

```sql
INSERT INTO orders (night_id, order_no, customer_name, submit_token)
VALUES (3, 2, 'Cora', gen_random_uuid()) RETURNING id, order_no, status, created_at;
```

```
 id  | order_no |  status  |          created_at
-----+----------+----------+-------------------------------
 113 |        2 | received | 2026-12-08 05:47:43.899927+00
```

I did not give it a `status` or a `created_at`: the database filled in `received` and the time. After all of the bad statements, the tables held 2 orders and 1 order line, so no bad row got in. The ids skip some numbers because failed inserts still use up identity values, which is normal.

## 10d. No SQL built from strings

```
git grep -nE "f[\"'].*(SELECT|INSERT|UPDATE|DELETE)" -- "*.py"
```

It printed nothing (exit code 1, which means no matches). I also searched for `.format(` or `%s` building SQL, and found nothing. The only two `session.execute(...)` calls in `app.py` run queries built with `db.select(...)`, so SQLAlchemy sends the values separately from the SQL.

## Result

| Layer | Stops |
| --- | --- |
| Browser | Honest mistakes: blank name, too many characters, a quantity out of range |
| Flask | Anything sent without the form: missing token, out-of-range quantities, sold-out or switched-off items, made-up actions |
| Database | Anything that still gets past Flask: missing parents, bad statuses, duplicates, blanks, and deletes that would destroy history |
