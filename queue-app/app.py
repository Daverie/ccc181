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
CANCELLED = "cancelled"  # set when the customer leaves the line; not part of the flow above

# Bootstrap badge colour per status. The badge text always says the status too.
STATUS_BADGE = {
    "received": "text-bg-secondary",
    "preparing": "text-bg-warning",
    "ready": "text-bg-success",
    "picked up": "text-bg-dark",
    CANCELLED: "text-bg-danger",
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
            items.append({"name": service["name"], "price": service["price"], "qty": qty})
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


@app.post("/queue/<int:ticket_id>/leave")
def leave(ticket_id):
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    if t["status"] == "received":
        t["status"] = CANCELLED
        flash(f"Order #{t['id']} was cancelled. You have left the line.", "info")
        return redirect(url_for("index"))
    if t["status"] == CANCELLED:
        flash(f"Order #{t['id']} was already cancelled.", "info")
        return redirect(url_for("index"))
    flash(f"Order #{t['id']} is already being prepared. Ask at the counter if you need to change it.", "warning")
    return redirect(url_for("ticket", ticket_id=t["id"]))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.route("/staff")
def staff_dashboard():
    return render_template("staff.html", tickets=active_tickets(), services=SERVICES)


@app.route("/staff/<int:ticket_id>/advance", methods=["POST"])
def advance(ticket_id):
    t = get_ticket(ticket_id)
    if t is None:
        abort(404)
    if t["status"] not in STATUSES:
        return redirect(url_for("staff_dashboard"))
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
