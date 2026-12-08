"""SkewerQ: an order tracker for Mika's skewer stall at a weekend night market.

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000
"""
import os
import uuid
from datetime import date, timedelta, timezone
from decimal import Decimal, InvalidOperation

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate
from sqlalchemy import func, tuple_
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


def active_menu_items():
    """Menu items that are on the menu (not switched off). Sold-out items are still shown, crossed out."""
    return db.session.scalars(db.select(MenuItem).filter_by(is_active=True).order_by(MenuItem.id)).all()


def parse_price(raw):
    """Turn form text into a price, or None if it is not a sensible amount."""
    try:
        price = Decimal(raw.strip())
    except (InvalidOperation, AttributeError):
        return None
    if not price.is_finite() or price < 0 or price > Decimal("999999.99"):
        return None
    return price.quantize(Decimal("0.01"))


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


def people_ahead(order):
    """Count orders tonight that are still waiting for the kitchen and arrived before this one.

    Nothing is stored for this: the database counts it each time, so it is always right.
    """
    stmt = (
        db.select(func.count())
        .select_from(Order)
        .where(
            Order.night_id == order.night_id,
            Order.status.in_(("received", "preparing")),
            tuple_(Order.created_at, Order.id) < tuple_(order.created_at, order.id),
        )
    )
    return db.session.scalar(stmt)


PH_TIME = timezone(timedelta(hours=8))  # Philippine time has no daylight saving


@app.template_filter("local")
def local_time(value):
    """Show a database time in Philippine time, e.g. Dec 07, 08:01 PM."""
    return value.astimezone(PH_TIME).strftime("%b %d, %I:%M %p") if value else ""


@app.template_filter("peso")
def peso(value):
    value = Decimal(value)
    return f"₱{value:,.0f}" if value == value.to_integral_value() else f"₱{value:,.2f}"


@app.context_processor
def inject_helpers():
    return {"STATUSES": STATUSES, "STATUS_BADGE": STATUS_BADGE}


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/join")
def join_form():
    # A fresh random token goes into the form. The same form sent twice has the same token.
    return render_template("join.html", services=active_menu_items(), tickets=active_orders(),
                           form={"submit_token": str(uuid.uuid4())}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    note = form.get("note", "").strip()

    try:
        token = uuid.UUID(form.get("submit_token", ""))
    except ValueError:
        # Not our form (or an old page): refuse it, and hand back a fresh form
        flash("This page has expired. Please fill in the form again.", "danger")
        return render_template("join.html", services=active_menu_items(), tickets=active_orders(),
                               form={"submit_token": str(uuid.uuid4())}, errors={}), 400

    # The same form sent twice (a double tap that got past the browser) must not make two orders.
    existing = order_by_token(token)
    if existing is not None:
        flash(f"This order was already placed. Your order number is #{existing.order_no}.", "info")
        return redirect(url_for("ticket", ticket_id=existing.id))

    menu = active_menu_items()  # an item that is switched off is treated like one that does not exist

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
        return render_template("join.html", services=active_menu_items(), tickets=active_orders(),
                               form=form, errors={}), 409

    flash(f"You joined the line. Your order number is #{order.order_no}.", "success")
    return redirect(url_for("ticket", ticket_id=order.id))


@app.get("/queue/<int:ticket_id>")
def ticket(ticket_id):
    order = db.get_or_404(Order, ticket_id)  # a 404 page for an order that does not exist
    return render_template("ticket.html", ticket=order, ahead=people_ahead(order))


@app.get("/queue/<int:ticket_id>/status.json")
def ticket_status(ticket_id):
    order = db.get_or_404(Order, ticket_id)
    ahead = people_ahead(order)
    return {"status": order.status, "ahead": ahead, "wait_minutes": (ahead + 1) * 4}


@app.post("/queue/<int:ticket_id>/leave")
def leave(ticket_id):
    order = db.get_or_404(Order, ticket_id)
    if order.status == "received":
        order.status = CANCELLED  # soft delete: the row stays, so staff can report how many people left
        db.session.commit()
        flash(f"Order #{order.order_no} was cancelled. You have left the line.", "info")
        return redirect(url_for("index"))
    if order.status in ("preparing", "ready"):
        flash(f"Order #{order.order_no} is already being prepared. Ask at the counter if you need to change it.", "warning")
        return redirect(url_for("ticket", ticket_id=order.id))
    flash(f"Order #{order.order_no} is no longer active.", "info")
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
    stmt = (
        db.select(Order)
        .where(Order.status.in_(("received", "preparing", "ready")))
        .order_by(Order.created_at, Order.id)
    )
    if service_id:
        stmt = stmt.where(Order.items.any(OrderItem.menu_item_id == service_id))
    queue = db.session.scalars(stmt).all()

    # ★ Still to cook: how many of each menu item are in orders that are not ready yet
    menu = all_menu_items()
    to_cook = {item.id: 0 for item in menu}
    rows = db.session.execute(
        db.select(OrderItem.menu_item_id, func.sum(OrderItem.quantity))
        .join(Order)
        .where(Order.status.in_(("received", "preparing")))
        .group_by(OrderItem.menu_item_id)
    )
    for menu_item_id, total in rows:
        to_cook[menu_item_id] = int(total)

    waiting = db.session.scalar(db.select(func.count()).select_from(Order).where(Order.status == "received"))
    return render_template("staff.html", queue=queue, services=menu, selected=service_id,
                           to_cook=to_cook, waiting=waiting)


def back_to_dashboard():
    return redirect(url_for("staff_dashboard", service_id=request.form.get("service_id", type=int)))


@app.post("/staff/start-next")
def start_next():
    # skip_locked: if two staff press the button at the same moment, each gets a different order
    stmt = (
        db.select(Order)
        .where(Order.status == "received")
        .order_by(Order.created_at, Order.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    order = db.session.scalar(stmt)
    if order is None:
        flash("No orders are waiting.", "info")
    else:
        order.status = "preparing"
        db.session.commit()
        flash(f"Order #{order.order_no} ({order.customer_name}) is now preparing.", "info")
    return back_to_dashboard()


@app.post("/staff/tickets/<int:ticket_id>/<action>")
def staff_action(ticket_id, action):
    rule = TRANSITIONS.get(action)
    if rule is None:
        abort(404)
    order = db.get_or_404(Order, ticket_id)
    allowed, new_status = rule
    if order.status not in allowed:
        flash(f"Order #{order.order_no} is {order.status}, so that action is not available.", "warning")
    else:
        order.status = new_status
        db.session.commit()
        flash(f"Order #{order.order_no} marked {new_status}.", "info")
    return back_to_dashboard()


@app.post("/staff/tickets/<int:ticket_id>/delete")
def delete_ticket(ticket_id):
    order = db.get_or_404(Order, ticket_id)
    number = order.order_no
    db.session.delete(order)  # hard delete: the row and its order lines are gone for good
    db.session.commit()
    flash(f"Order #{number} was deleted.", "warning")
    return back_to_dashboard()


@app.post("/staff/service/<int:service_id>/toggle")
def toggle_service(service_id):
    item = db.get_or_404(MenuItem, service_id)
    item.is_available = not item.is_available
    db.session.commit()
    return back_to_dashboard()


# ---- Manage the menu (create, read, update, delete) ----------------------------------------
@app.get("/staff/menu")
def menu_list():
    return render_template("menu.html", items=all_menu_items())


@app.post("/staff/menu")
def menu_create():
    name = request.form.get("name", "").strip()
    price = parse_price(request.form.get("price", ""))
    if not name or len(name) > 60 or price is None:
        flash("Enter a name (up to 60 characters) and a price of 0 or more.", "danger")
        return redirect(url_for("menu_list"))
    db.session.add(MenuItem(name=name, price=price))
    try:
        db.session.commit()
        flash(f"“{name}” added to the menu.", "success")
    except IntegrityError:
        db.session.rollback()
        flash(f"An item named “{name}” already exists.", "danger")
    return redirect(url_for("menu_list"))


@app.post("/staff/menu/<int:item_id>")
def menu_edit(item_id):
    item = db.get_or_404(MenuItem, item_id)
    name = request.form.get("name", "").strip()
    price = parse_price(request.form.get("price", ""))
    if not name or len(name) > 60 or price is None:
        flash("Enter a name (up to 60 characters) and a price of 0 or more.", "danger")
        return redirect(url_for("menu_list"))
    item.name = name
    item.price = price
    item.is_active = request.form.get("active") == "on"  # an unticked box is not sent at all
    try:
        db.session.commit()
        flash(f"“{item.name}” saved.", "success")
    except IntegrityError:
        db.session.rollback()
        flash(f"An item named “{name}” already exists.", "danger")
    return redirect(url_for("menu_list"))


@app.post("/staff/menu/<int:item_id>/delete")
def menu_delete(item_id):
    item = db.get_or_404(MenuItem, item_id)
    if item.order_items:
        flash(f"“{item.name}” is on past orders, so it cannot be deleted. Switch it off instead.", "danger")
        return redirect(url_for("menu_list"))
    name = item.name
    try:
        db.session.delete(item)
        db.session.commit()
        flash(f"“{name}” deleted.", "warning")
    except IntegrityError:  # an order used it a moment after the check above
        db.session.rollback()
        flash(f"“{name}” is on past orders, so it cannot be deleted. Switch it off instead.", "danger")
    return redirect(url_for("menu_list"))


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
