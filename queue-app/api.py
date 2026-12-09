"""JSON API v1 for SkewerQ."""
import uuid
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, current_app, render_template, request, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from models import MarketNight, MenuItem, Order, OrderItem, db
from queries import call_next, queue_position

api = Blueprint("api", __name__, url_prefix="/api/v1")

API_STATUSES = {"received", "preparing", "ready", "picked up", "cancelled", "no-show"}

# Allowed status transitions for an order (state machine)
NEXT = {
    "received": {"preparing", "cancelled"},
    "preparing": {"ready", "cancelled", "received"},
    "ready": {"picked up", "no-show", "preparing"},
}


def problem(status, title, errors=None):
    """Every API error has the same shape: {"title": ..., "status": ..., "errors": {...}}."""
    body = {"title": title, "status": status}
    if errors:
        body["errors"] = errors
    return body, status


@api.errorhandler(HTTPException)
def http_error(e):
    return problem(e.code, e.name)


@api.app_errorhandler(404)
@api.app_errorhandler(405)
def routing_error(e):
    # A wrong URL or method never reaches the blueprint, so catch it app-wide
    # and answer in JSON only for API paths. HTML pages keep their normal pages.
    if request.path.startswith(api.url_prefix):
        return problem(e.code, e.name)
    if e.code == 404:
        return render_template("404.html"), 404
    return e


@api.errorhandler(Exception)
def server_error(e):
    db.session.rollback()
    current_app.logger.exception(e)
    return problem(500, "Something went wrong.")


# --- Serializers ---

def service_json(s):
    return {
        "id": s.id,
        "name": s.name,
        "price": float(s.price),
        "is_available": s.is_available,
        "is_active": s.is_active,
    }


def ticket_json(t):
    position, in_line = queue_position(t.id)
    return {
        "id": t.id,
        "order_no": t.order_no,
        "customer_name": t.customer_name,
        "note": t.note,
        "status": t.status,
        "items": [
            {
                "menu_item_id": line.menu_item_id,
                "name": line.menu_item.name,
                "quantity": line.quantity,
                "unit_price": float(line.unit_price),
            }
            for line in t.items
        ],
        "total": float(t.total),
        "position": position,
        "in_line": in_line,
        "created_at": t.created_at.isoformat(),
        "called_at": t.called_at.isoformat() if t.called_at else None,
    }


# --- Validators & Helpers ---

def validate_ticket(data):
    errors = {}
    validated_items = []

    raw_name = data.get("customer_name") if "customer_name" in data else data.get("name")
    if not isinstance(raw_name, str) or not raw_name.strip() or len(raw_name.strip()) > 80:
        errors["customer_name"] = "Required, up to 80 characters."

    note = data.get("note")
    if note is not None and (not isinstance(note, str) or len(note.strip()) > 200):
        errors["note"] = "Must be a string up to 200 characters."

    items = data.get("items")
    if not isinstance(items, list) or len(items) == 0:
        errors["items"] = "Must be a non-empty list of {menu_item_id, quantity} objects."
        return errors, validated_items

    seen_ids = set()
    for idx, entry in enumerate(items):
        if not isinstance(entry, dict):
            errors[f"items[{idx}]"] = "Each item must be an object."
            continue

        mid = entry.get("menu_item_id")
        qty = entry.get("quantity")

        if not isinstance(mid, int) or isinstance(mid, bool):
            errors[f"items[{idx}].menu_item_id"] = "Required integer."
            menu_item = None
        elif mid in seen_ids:
            errors[f"items[{idx}].menu_item_id"] = "Duplicate menu item; combine quantities instead."
            menu_item = None
        else:
            seen_ids.add(mid)
            menu_item = db.session.get(MenuItem, mid)
            if menu_item is None or not menu_item.is_active:
                errors[f"items[{idx}].menu_item_id"] = "No such menu item."
            elif not menu_item.is_available:
                errors[f"items[{idx}].menu_item_id"] = f"{menu_item.name} is currently sold out."

        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1 or qty > 50:
            errors[f"items[{idx}].quantity"] = "Must be an integer between 1 and 50."

        if menu_item is not None and f"items[{idx}].menu_item_id" not in errors and f"items[{idx}].quantity" not in errors:
            validated_items.append((menu_item, qty))

    return errors, validated_items


def _get_or_create_tonight():
    today = date.today()
    night = db.session.scalar(db.select(MarketNight).filter_by(night_date=today))
    if night is None:
        night = MarketNight(night_date=today)
        db.session.add(night)
        try:
            db.session.flush()
        except IntegrityError:
            db.session.rollback()
            night = db.session.scalar(db.select(MarketNight).filter_by(night_date=today))
    return night


def validate_menu_item(data, partial=False):
    errors = {}
    cleaned = {}

    if not partial or "name" in data:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
            errors["name"] = "Required, up to 80 characters."
        else:
            cleaned["name"] = name.strip()

    if not partial or "price" in data:
        raw_price = data.get("price")
        if isinstance(raw_price, bool) or not isinstance(raw_price, (int, float, str)):
            errors["price"] = "Required positive number."
        else:
            try:
                price = Decimal(str(raw_price)).quantize(Decimal("0.01"))
                if price <= 0 or price > Decimal("9999.99"):
                    errors["price"] = "Must be between 0.01 and 9999.99."
                else:
                    cleaned["price"] = price
            except InvalidOperation:
                errors["price"] = "Invalid decimal price."

    if "is_available" in data:
        if not isinstance(data["is_available"], bool):
            errors["is_available"] = "Must be true or false."
        else:
            cleaned["is_available"] = data["is_available"]
    elif not partial:
        cleaned["is_available"] = True

    if "is_active" in data:
        if not isinstance(data["is_active"], bool):
            errors["is_active"] = "Must be true or false."
        else:
            cleaned["is_active"] = data["is_active"]
    elif not partial:
        cleaned["is_active"] = True

    if partial and not cleaned and not errors:
        errors["body"] = "Provide at least one field to update (name, price, is_available, is_active)."

    return errors, cleaned


# --- Read Endpoints (Part 7) ---

@api.get("/services")
def list_services():
    stmt = db.select(MenuItem).filter_by(is_active=True).order_by(MenuItem.id)
    return [service_json(s) for s in db.session.scalars(stmt)]


@api.get("/tickets")
def list_tickets():
    status = request.args.get("status", "received")
    if status not in API_STATUSES:
        return problem(400, f"Unknown status '{status}'.")

    limit = min(max(request.args.get("limit", 20, type=int), 1), 100)
    offset = max(request.args.get("offset", 0, type=int), 0)

    base = db.select(Order).filter_by(status=status)
    service_id = request.args.get("service_id", type=int)
    if service_id:
        base = base.where(Order.items.any(OrderItem.menu_item_id == service_id))

    total = db.session.scalar(db.select(func.count()).select_from(base.subquery()))
    items = db.session.scalars(
        base.order_by(Order.created_at, Order.id).limit(limit).offset(offset)
    ).all()

    return {
        "items": [ticket_json(t) for t in items],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@api.get("/tickets/<int:ticket_id>")
def get_ticket(ticket_id):
    return ticket_json(db.get_or_404(Order, ticket_id))


# --- Write Endpoints (Part 8a, 8b, 8c) ---

@api.post("/tickets")
def create_ticket():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")

    errors, validated_items = validate_ticket(data)
    if errors:
        return problem(422, "Invalid order.", errors)

    raw_name = data.get("customer_name") if "customer_name" in data else data.get("name")
    customer_name = raw_name.strip()
    note = data["note"].strip() if isinstance(data.get("note"), str) and data["note"].strip() else None

    night = _get_or_create_tonight()
    # Lock tonight's MarketNight row so concurrent orders get sequential order_no values
    db.session.execute(
        db.select(MarketNight.id).where(MarketNight.id == night.id).with_for_update()
    )
    max_no = db.session.scalar(
        db.select(func.coalesce(func.max(Order.order_no), 0)).where(Order.night_id == night.id)
    )

    order = Order(
        night_id=night.id,
        order_no=max_no + 1,
        customer_name=customer_name,
        note=note,
        status="received",
        submit_token=str(uuid.uuid4()),
    )
    db.session.add(order)
    db.session.flush()

    for menu_item, qty in validated_items:
        db.session.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=menu_item.id,
                quantity=qty,
                unit_price=menu_item.price,
            )
        )

    db.session.commit()
    return ticket_json(order), 201, {"Location": url_for("api.get_ticket", ticket_id=order.id)}


@api.patch("/tickets/<int:ticket_id>")
def update_ticket(ticket_id):
    t = db.get_or_404(Order, ticket_id)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "status" not in data:
        return problem(422, "Invalid change.", {"status": "Required."})

    new_status = data["status"]
    if new_status not in API_STATUSES:
        return problem(422, "Invalid change.", {"status": f"Must be one of {sorted(API_STATUSES)}."})

    if new_status not in NEXT.get(t.status, set()):
        return problem(409, f"Cannot go from '{t.status}' to '{new_status}'.")

    t.status = new_status
    if new_status == "preparing" and t.called_at is None:
        t.called_at = func.now()

    db.session.commit()
    return ticket_json(t)


@api.delete("/tickets/<int:ticket_id>")
def delete_ticket(ticket_id):
    db.session.delete(db.get_or_404(Order, ticket_id))
    db.session.commit()
    return "", 204


@api.post("/services/<int:service_id>/call-next")
def api_call_next(service_id):
    db.get_or_404(MenuItem, service_id)
    t = call_next(service_id)
    if t is None:
        return problem(409, "No orders are waiting for this menu item.")
    return ticket_json(t)


# --- Make it yours: Menu Items Resource ---

@api.get("/menu-items")
def list_menu_items():
    stmt = db.select(MenuItem).order_by(MenuItem.id)
    return [service_json(item) for item in db.session.scalars(stmt)]


@api.get("/menu-items/<int:item_id>")
def get_menu_item(item_id):
    return service_json(db.get_or_404(MenuItem, item_id))


@api.post("/menu-items")
def create_menu_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")

    errors, cleaned = validate_menu_item(data, partial=False)
    if "name" in cleaned:
        existing = db.session.scalar(
            db.select(MenuItem).where(func.lower(MenuItem.name) == cleaned["name"].lower())
        )
        if existing is not None:
            errors["name"] = "A menu item with that name already exists."

    if errors:
        return problem(422, "Invalid menu item.", errors)

    item = MenuItem(**cleaned)
    db.session.add(item)
    db.session.commit()
    return service_json(item), 201, {"Location": url_for("api.get_menu_item", item_id=item.id)}


@api.patch("/menu-items/<int:item_id>")
def update_menu_item(item_id):
    item = db.get_or_404(MenuItem, item_id)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")

    errors, cleaned = validate_menu_item(data, partial=True)
    if "name" in cleaned:
        existing = db.session.scalar(
            db.select(MenuItem).where(
                func.lower(MenuItem.name) == cleaned["name"].lower(),
                MenuItem.id != item.id,
            )
        )
        if existing is not None:
            errors["name"] = "A menu item with that name already exists."

    if errors:
        return problem(422, "Invalid menu item update.", errors)

    for key, value in cleaned.items():
        setattr(item, key, value)

    db.session.commit()
    return service_json(item)