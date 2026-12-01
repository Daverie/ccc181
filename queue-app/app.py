"""SkewerQ: an order tracker for Mika's skewer stall at a weekend night market.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
from datetime import datetime

from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable

# What the stall actually sells. "available" is the sold-out toggle.
SERVICES = [
    {"id": 1, "name": "Pork barbecue skewer", "price": 25, "available": True},
    {"id": 2, "name": "Chicken inasal skewer", "price": 30, "available": True},
    {"id": 3, "name": "Grilled squid skewer", "price": 45, "available": True},
    {"id": 4, "name": "Calamansi iced tea", "price": 35, "available": True},
]

# The order every ticket moves through, one tap at a time.
STATUSES = ["received", "preparing", "ready", "picked up"]

# In-memory data for the MVP. A real app would load this from a database.
TICKETS = []
_next_ticket_id = 1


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
    return [t for t in TICKETS if t["status"] != "picked up"]


@app.context_processor
def inject_helpers():
    return {"ticket_total": ticket_total, "STATUSES": STATUSES}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/join")
def join_form():
    return render_template("join.html", services=SERVICES, tickets=active_tickets())


@app.route("/order", methods=["POST"])
def place_order():
    global _next_ticket_id

    name = request.form.get("name", "").strip()
    note = request.form.get("note", "").strip()
    items = []
    for service in SERVICES:
        try:
            qty = int(request.form.get(f"qty_{service['id']}", 0))
        except ValueError:
            qty = 0
        if qty > 0 and service["available"]:
            items.append({"name": service["name"], "price": service["price"], "qty": min(qty, 20)})

    if not name or not items:
        flash("Add your name and at least one item to place an order.", "danger")
        return render_template(
            "join.html", services=SERVICES, tickets=active_tickets()
        ), 400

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
    flash(f"Order #{ticket['id']} placed. Keep this page open to see your status.", "success")
    return redirect(url_for("ticket", ticket_id=ticket["id"]))


@app.route("/queue/<int:ticket_id>")
def ticket(ticket_id):
    # <int:ticket_id> only matches numbers, so /queue/abc returns 404.
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    return render_template("ticket.html", ticket=t, ahead=people_ahead(t))


@app.route("/staff")
def staff_dashboard():
    return render_template("staff.html", tickets=active_tickets(), services=SERVICES)


@app.route("/staff/<int:ticket_id>/advance", methods=["POST"])
def advance(ticket_id):
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    position = STATUSES.index(t["status"])
    if position < len(STATUSES) - 1:
        t["status"] = STATUSES[position + 1]
    return redirect(url_for("staff_dashboard"))


@app.route("/staff/service/<int:service_id>/toggle", methods=["POST"])
def toggle_service(service_id):
    s = get_service(service_id)
    if s is None:
        abort(404)
    s["available"] = not s["available"]
    return redirect(url_for("staff_dashboard"))


if __name__ == "__main__":
    # Lets you also start the app with: python app.py
    app.run(debug=True)
