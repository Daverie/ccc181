"""SkewerQ: an order tracker for Mika's skewer stall at a weekend night market.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
import os
import uuid
from datetime import date
from decimal import Decimal

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import MarketNight, MenuItem, Order, OrderItem, db  # importing models also registers every table class

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)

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

MAX_QTY = 20


def all_menu_items():
    """Every menu item, in menu order."""
    return db.session.scalars(db.select(MenuItem).order_by(MenuItem.id)).all()


def active_orders():
    """Tonight's orders that are not finished yet, oldest first."""
    return db.session.scalars(
        db.select(Order)
        .join(MarketNight)
        .where(MarketNight.night_date == date.today(), Order.status.in_(("received", "preparing", "ready")))
        .order_by(Order.created_at, Order.id)
    ).all()


def get_or_create_night():
    """Today's market night. The stall's local date decides which night an order belongs to."""
    today = date.today()
    night = db.session.scalar(db.select(MarketNight).filter_by(night_date=today))
    if night is None:
        db.session.add(MarketNight(night_date=today))
        try:
            db.session.commit()
        except IntegrityError:  # another request created tonight a moment earlier
            db.session.rollback()
        night = db.session.scalar(db.select(MarketNight).filter_by(night_date=today))
    return night


def order_by_token(token):
    return db.session.scalar(db.select(Order).filter_by(submit_token=token))


def ticket_total(ticket):
    return sum(i["price"] * i["qty"] for i in ticket["items"])


@app.template_filter("peso")
def peso(value):
    value = Decimal(value)
    return f"₱{value:,.0f}" if value == value.to_integral_value() else f"₱{value:,.2f}"


@app.context_processor
def inject_helpers():
    return {"ticket_total": ticket_total, "STATUSES": STATUSES, "STATUS_BADGE": STATUS_BADGE}


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/join")
def join_form():
    # A fresh random token goes into the form. The same form sent twice has the same token.
    return render_template("join.html", services=all_menu_items(), tickets=active_orders(),
                           form={"submit_token": str(uuid.uuid4())}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    note = form.get("note", "").strip()

    try:
        token = uuid.UUID(form.get("submit_token", ""))
    except ValueError:
        flash("This page has expired. Please fill in the form again.", "danger")
        return redirect(url_for("join_form"))

    # The same form sent twice (a double tap that got past the browser) must not make two orders.
    existing = order_by_token(token)
    if existing is not None:
        flash(f"This order was already placed. Your order number is #{existing.order_no}.", "info")
        return redirect(url_for("ticket", ticket_id=existing.id))

    menu = all_menu_items()

    # Never trust form input: the server checks every field, even if the browser did too.
    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    elif len(name) > 30:
        errors["name"] = "Use 30 characters or fewer for your name."
    if len(note) > 80:
        errors["note"] = "Keep special requests to 80 characters or fewer."

    chosen = []  # (menu item, quantity)
    for item in menu:
        key = f"qty_{item.id}"
        raw = form.get(key, "").strip() or "0"
        try:
            qty = int(raw)
        except ValueError:
            errors[key] = "Enter a whole number."
            continue
        if qty < 0 or qty > MAX_QTY:
            errors[key] = f"Choose between 0 and {MAX_QTY}."
        elif qty > 0 and not item.is_available:
            errors[key] = f"{item.name} is sold out."
        elif qty > 0:
            chosen.append((item, qty))
    if not chosen and not any(k.startswith("qty_") for k in errors):
        errors["items"] = "Choose at least one item."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template("join.html", services=menu, tickets=active_orders(),
                               form=form, errors=errors), 400

    # Take the next order number for tonight. Locking tonight's row makes customers who order at the
    # same moment take their numbers one at a time. UNIQUE (night_id, order_no) is the safety net.
    for _attempt in range(5):
        night = get_or_create_night()
        db.session.execute(db.select(MarketNight.id).where(MarketNight.id == night.id).with_for_update())
        next_no = db.session.scalar(
            db.select(func.coalesce(func.max(Order.order_no), 0) + 1).where(Order.night_id == night.id)
        )
        order = Order(night_id=night.id, order_no=next_no, customer_name=name, note=note or None, submit_token=token)
        order.items = [OrderItem(menu_item_id=item.id, quantity=qty, unit_price=item.price) for item, qty in chosen]
        db.session.add(order)
        try:
            db.session.commit()
            break
        except IntegrityError:
            db.session.rollback()
            existing = order_by_token(token)
            if existing is not None:  # the same form arrived twice at the same moment
                flash(f"This order was already placed. Your order number is #{existing.order_no}.", "info")
                return redirect(url_for("ticket", ticket_id=existing.id))
            # otherwise another customer took our number: loop and try the next one
    else:
        flash("Something went wrong saving your order. Please try again.", "danger")
        return render_template("join.html", services=all_menu_items(), tickets=active_orders(),
                               form=form, errors={}), 409

    flash(f"You joined the line. Your order number is #{order.order_no}.", "success")
    return redirect(url_for("ticket", ticket_id=order.id))


# ---------------------------------------------------------------------------------------------
# Parts 8 and 9 replace everything below this line. These routes still use the old in-memory
# lists, which are gone, so they raise an error until they are rewritten.
# ---------------------------------------------------------------------------------------------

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


STARTING_MENU = [
    ("Pork barbecue skewer", 25),
    ("Chicken inasal skewer", 30),
    ("Grilled squid skewer", 45),
    ("Calamansi iced tea", 35),
]


@app.cli.command("seed")
def seed():
    """Add the starting menu items if they are not there yet."""
    for name, price in STARTING_MENU:
        exists = db.session.scalar(db.select(MenuItem).filter_by(name=name))
        if exists is None:
            db.session.add(MenuItem(name=name, price=Decimal(price)))
    db.session.commit()
    print("Menu items are ready.")


if __name__ == "__main__":
    # Lets you also start the app with: python app.py
    app.run(debug=True)
