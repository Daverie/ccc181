"""JSON API v1 for SkewerQ."""
from flask import Blueprint, current_app, render_template, request
from sqlalchemy import func
from werkzeug.exceptions import HTTPException

from models import MenuItem, Order, OrderItem, db
from queries import queue_position

api = Blueprint("api", __name__, url_prefix="/api/v1")

API_STATUSES = {"received", "preparing", "ready", "picked up", "cancelled", "no-show"}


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


def service_json(s):
    return {
        "id": s.id,
        "name": s.name,
        "price": float(s.price),
        "is_available": s.is_available,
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