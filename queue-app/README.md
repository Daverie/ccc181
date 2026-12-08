# SkewerQ

SkewerQ is an order tracker for Mika's skewer stall at a weekend night market, where 30+ people crowd the counter during the dinner rush and paper slips get lost. Customers place an order from their phone, get a ticket number, and watch their order move from received to preparing to ready, while the crew uses the kitchen view to see the oldest orders first, advance them with one tap, and mark items sold out. To run it, create a virtual environment (`python -m venv .venv`), activate it (`.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on macOS/Linux), install the packages with `pip install -r requirements.txt`, then start the app with `flask --app app run --debug` and open http://127.0.0.1:5000.

## Routes

| URL | What you see |
|---|---|
| `/` | A short welcome with a large **Order now** button |
| `GET /join` | The order form (`join_form`): menu quantities, name, special requests, and the orders in line |
| `POST /join` | Validates the form on the server (`join`). Shows errors with a 400, or redirects to the order page |
| `/queue/<int:ticket_id>` | A customer's ticket with its `status`, people ahead, and an estimated wait. Refreshes every 5 seconds |
| `GET /staff` | The staff dashboard (`staff_dashboard`): active orders in a table, oldest first, with an item filter (`?service_id=`), a **★ Still to cook** count per menu item, and sold-out toggles |
| `POST /staff/start-next` | Starts the oldest order that is still `received` |
| `POST /staff/tickets/<id>/<action>` | `start`, `ready`, `pickup`, `no-show` or `cancel`. Only valid moves are accepted. Changes use POST, never links |

Every page extends `templates/base.html`, a Bootstrap 5 layout with a navbar that collapses on a phone, a flash-message area and a footer (Bootstrap is loaded from a CDN, so you need an internet connection).

Orders are stored in memory, so they reset whenever the server restarts.

**Staff pages are open for now.** Anyone who knows `/staff` can use them. Staff login comes in a later week.

See [`docs/requirements.md`](docs/requirements.md) for the full list of requirements and their status.

## Database (PostgreSQL in Docker)

The database runs in a container, with its password kept in a `.env` file that is never committed.

```bash
cp .env.example .env        # then edit .env and choose your own password (in both lines)
docker compose up -d        # start the database
docker compose ps           # wait until it says "healthy"
docker compose exec db psql -U skewerq    # open a SQL prompt (\q to quit)
docker compose down         # stop it; the data stays in the volume
```

`docker compose down -v` also deletes the volume and all the data.

Create the tables and add the starting menu (run these after the database is healthy, and again after every `git pull`):

```bash
flask --app app db upgrade   # runs the migration scripts in migrations/versions/
flask --app app seed         # adds the starting menu items; safe to run twice
```

Never use `db.create_all()`. When a model changes, run `flask --app app db migrate -m "what changed"`, read the new script, then `db upgrade`.

## Staff pages are open for now

Anyone who knows `/staff` or `/staff/menu` can use them. Staff login comes in Week 11. A GitHub issue titled **Protect staff routes (Week 11)** tracks it.

Everything that changes data (staff actions, leaving the line, deleting an order, and managing the menu) is a POST, never a plain link.
