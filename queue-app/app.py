"""SkewerQ: an order tracker for Mika's skewer stall at a weekend night market.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
import os
from datetime import datetime
from decimal import Decimal

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate

from models import MenuItem, db  # importing models also registers every table class with SQLAlchemy

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)

# What the stall actually sells. "available" is the sold-out toggle.
SERVICES = [
    {"id": 1, "name": "Pork barbecue skewer", "price": 25, "available": True},
    {"id": 2, "name": "Chicken inasal skewer", "price": 30, "available": True},
    {"id": 3, "name": "Grilled squid skewer", "price": 45, "available": True},
    {"id": 4, "name": "Calamansi iced tea", "price": 35, "available": True},
]

# The order every ticket moves through, one tap at a time.
STATUSES = ["received", "preparing", "ready", "picked up"]
CANCELLED = "cancelled"  # set when the customer leaves the line, or staff cancel; not part of the flow above
NO_SHOW = "no-show"      # ready, but nobody came to collect it

# Bootstrap badge colour per status. The badge text always says the status too.
STATUS_BADGE = {
    "received": "text-bg-secondary",
    "preparing": "text-bg-warning",
    "ready": "text-bg-success",
    "picked up": "text-bg-dark",
    CANCELLED: "text-bg-danger",
    NO_SHOW: "text-bg-danger",
}

# In-memory data for the MVP. A real app would load this from a database.
TICKETS = []
_next_ticket_id = 1
MAX_QTY = 20


def get_service(service_id):
    return next((s for s in SERVICES if s["id"] == service_id), None)


def get_ticket(ticket_id):
    return next((t for t in TICKETS if t["id"] == ticket_id), None)


def ticket_total(ticket):
    return sum(i["price"] * i["qty"] for i in ticket["items"])


def people_ahead(ticket):
    """Tickets made earlier that the kitchen has not finished yet."""
    return sum(
        1
        for t in TICKETS
        if t["id"] < ticket["id"] and t["status"] in ("received", "preparing")
    )


def active_tickets():
    return [t for t in TICKETS if t["status"] in STATUSES[:-1]]


@app.context_processor
def inject_helpers():
    return {"ticket_total": ticket_total, "STATUSES": STATUSES, "STATUS_BADGE": STATUS_BADGE}


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/join")
def join_form():
    return render_template("join.html", services=SERVICES, tickets=active_tickets(), form={}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    note = form.get("note", "").strip()

    # Never trust form input: the server checks every field, even if the browser did too.
    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    elif len(name) > 30:
        errors["name"] = "Use 30 characters or fewer for your name."
    if len(note) > 80:
        errors["note"] = "Keep special requests to 80 characters or fewer."

    items = []
    for service in SERVICES:
        key = f"qty_{service['id']}"
        raw = form.get(key, "").strip() or "0"
        try:
            qty = int(raw)
        except ValueError:
            errors[key] = "Enter a whole number."
            continue
        if qty < 0 or qty > MAX_QTY:
            errors[key] = f"Choose between 0 and {MAX_QTY}."
        elif qty > 0 and not service["available"]:
            errors[key] = f"{service['name']} is sold out."
        elif qty > 0:
            items.append({"service_id": service["id"], "name": service["name"], "price": service["price"], "qty": qty})
    if not items and not any(k.startswith("qty_") for k in errors):
        errors["items"] = "Choose at least one item."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template(
            "join.html", services=SERVICES, tickets=active_tickets(), form=form, errors=errors
        ), 400

    global _next_ticket_id
    ticket = {
        "id": _next_ticket_id,
        "name": name,
        "items": items,
        "note": note,
        "status": "received",
        "created": datetime.now(),
    }
    _next_ticket_id += 1
    TICKETS.append(ticket)
    flash(f"You joined the line. Your order number is #{ticket['id']}.", "success")
    return redirect(url_for("ticket", ticket_id=ticket["id"]))


@app.get("/queue/<int:ticket_id>")
def ticket(ticket_id):
    # <int:ticket_id> only matches numbers, so /queue/abc returns 404.
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    # One kitchen, so "ahead" means earlier orders that are still received or preparing.
    return render_template("ticket.html", ticket=t, ahead=people_ahead(t))


@app.get("/queue/<int:ticket_id>/status.json")
def ticket_status(ticket_id):
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    ahead = people_ahead(t)
    return {"status": t["status"], "ahead": ahead, "wait_minutes": (ahead + 1) * 4}


@app.post("/queue/<int:ticket_id>/leave")
def leave(ticket_id):
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    if t["status"] == "received":
        t["status"] = CANCELLED
        flash(f"Order #{t['id']} was cancelled. You have left the line.", "info")
        return redirect(url_for("index"))
    if t["status"] in ("preparing", "ready"):
        flash(f"Order #{t['id']} is already being prepared. Ask at the counter if you need to change it.", "warning")
        return redirect(url_for("ticket", ticket_id=t["id"]))
    flash(f"Order #{t['id']} is no longer active.", "info")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


# action name -> (statuses it may start from, status it sets)
TRANSITIONS = {
    "start": (("received",), "preparing"),
    "ready": (("preparing",), "ready"),
    "pickup": (("ready",), "picked up"),
    "no-show": (("ready",), NO_SHOW),
    "cancel": (("received", "preparing"), CANCELLED),
}


@app.get("/staff")
def staff_dashboard():
    service_id = request.args.get("service_id", type=int)
    queue = active_tickets()  # oldest first, because TICKETS is in order of arrival
    if service_id:
        queue = [t for t in queue if any(i["service_id"] == service_id for i in t["items"])]

    # ★ Still to cook: how many of each menu item are in orders not yet ready
    to_cook = {s["id"]: 0 for s in SERVICES}
    for t in TICKETS:
        if t["status"] in ("received", "preparing"):
            for i in t["items"]:
                to_cook[i["service_id"]] += i["qty"]

    waiting = sum(1 for t in TICKETS if t["status"] == "received")
    return render_template("staff.html", queue=queue, services=SERVICES, selected=service_id,
                           to_cook=to_cook, waiting=waiting)


@app.post("/staff/start-next")
def start_next():
    nxt = next((t for t in TICKETS if t["status"] == "received"), None)
    if nxt is None:
        flash("No orders are waiting.", "info")
    else:
        nxt["status"] = "preparing"
        flash(f"Order #{nxt['id']} ({nxt['name']}) is now preparing.", "info")
    return redirect(url_for("staff_dashboard", service_id=request.form.get("service_id", type=int)))


@app.post("/staff/tickets/<int:ticket_id>/<action>")
def staff_action(ticket_id, action):
    t = get_ticket(ticket_id)
    rule = TRANSITIONS.get(action)
    if t is None or rule is None:
        abort(404)
    allowed, new_status = rule
    if t["status"] not in allowed:
        flash(f"Order #{ticket_id} is {t['status']}, so that action is not available.", "warning")
    else:
        t["status"] = new_status
        flash(f"Order #{ticket_id} marked {new_status}.", "info")
    return redirect(url_for("staff_dashboard", service_id=request.form.get("service_id", type=int)))


@app.route("/staff/service/<int:service_id>/toggle", methods=["POST"])
def toggle_service(service_id):
    s = get_service(service_id)
    if s is None:
        abort(404)
    s["available"] = not s["available"]
    return redirect(url_for("staff_dashboard", service_id=request.form.get("service_id", type=int)))


@app.cli.command("seed")
def seed():
    """Add the starting menu items if they are not there yet."""
    for item in SERVICES:
        exists = db.session.scalar(db.select(MenuItem).filter_by(name=item["name"]))
        if exists is None:
            db.session.add(MenuItem(name=item["name"], price=Decimal(item["price"]), is_available=item["available"]))
    db.session.commit()
    print("Menu items are ready.")


if __name__ == "__main__":
    # Lets you also start the app with: python app.py
    app.run(debug=True)
