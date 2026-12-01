# SkewerQ

SkewerQ is an order tracker for Mika's skewer stall at a weekend night market, where 30+ people crowd the counter during the dinner rush and paper slips get lost. Customers place an order from their phone, get a ticket number, and watch their order move from received to preparing to ready, while the crew uses the kitchen view to see the oldest orders first, advance them with one tap, and mark items sold out. To run it, create a virtual environment (`python -m venv .venv`), activate it (`.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on macOS/Linux), install the packages with `pip install -r requirements.txt`, then start the app with `flask --app app run --debug` and open http://127.0.0.1:5000.

## Routes

| URL | What you see |
|---|---|
| `/` | A short welcome with a large **Order now** button |
| `GET /join` | The order form (`join_form`): menu quantities, name, special requests, and the orders in line |
| `POST /join` | Validates the form on the server (`join`). Shows errors with a 400, or redirects to the order page |
| `/queue/<int:ticket_id>` | A customer's ticket with its `status`, people ahead, and an estimated wait. Refreshes every 5 seconds |
| `/staff` | The staff dashboard (`staff_dashboard`): the kitchen view: oldest orders first, one-tap status button, sold-out toggles |

Every page extends `templates/base.html`, a Bootstrap 5 layout with a navbar that collapses on a phone, a flash-message area and a footer (Bootstrap is loaded from a CDN, so you need an internet connection).

Orders are stored in memory, so they reset whenever the server restarts.
