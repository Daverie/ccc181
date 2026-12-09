import uuid
from datetime import date, datetime
from decimal import Decimal

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()


class MenuItem(db.Model):
    """A dish or drink on the menu. (The course template calls this table `services`.)"""

    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    price: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    is_available: Mapped[bool] = mapped_column(default=True, server_default="true")  # sold out tonight?
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())  # still on the menu at all?

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="menu_item")

    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_menu_items_price"),
    )


class MarketNight(db.Model):
    """One market evening. Order numbers restart each night."""

    __tablename__ = "market_nights"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    night_date: Mapped[date] = mapped_column(Date, unique=True)

    orders: Mapped[list["Order"]] = relationship(back_populates="night")


class Order(db.Model):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    night_id: Mapped[int] = mapped_column(ForeignKey("market_nights.id", ondelete="RESTRICT"))
    order_no: Mapped[int]  # the short number customers see, such as #18
    customer_name: Mapped[str] = mapped_column(String(30))
    note: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(20), default="received", server_default="received")
    # A random code placed in the order form: the same form sent twice cannot make two orders.
    submit_token: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    called_at: Mapped[datetime | None] = mapped_column(db.DateTime(timezone=True))
    
    night: Mapped["MarketNight"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", passive_deletes=True
    )

    @property
    def total(self) -> Decimal:
        """The order total. It is computed from the lines, never stored."""
        return sum((line.quantity * line.unit_price for line in self.items), Decimal(0))

    __table_args__ = (
        UniqueConstraint("night_id", "order_no", name="uq_orders_night_order_no"),
        CheckConstraint("order_no > 0", name="ck_orders_order_no"),
        CheckConstraint("length(btrim(customer_name)) > 0", name="ck_orders_customer_name"),
        CheckConstraint(
            "status IN ('received', 'preparing', 'ready', 'picked up', 'cancelled', 'no-show')",
            name="ck_orders_status",
        ),
        Index("orders_queue_idx", "night_id", "status", "created_at"),
    )


class OrderItem(db.Model):
    """One menu item on one order. This is the join table between orders and menu items."""

    __tablename__ = "order_items"

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True)
    menu_item_id: Mapped[int] = mapped_column(ForeignKey("menu_items.id", ondelete="RESTRICT"), primary_key=True)
    quantity: Mapped[int]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(8, 2))  # the price on that night

    order: Mapped["Order"] = relationship(back_populates="items")
    menu_item: Mapped["MenuItem"] = relationship(back_populates="order_items")

    __table_args__ = (
        CheckConstraint("quantity BETWEEN 1 AND 20", name="ck_order_items_quantity"),
        CheckConstraint("unit_price >= 0", name="ck_order_items_unit_price"),
    )


class StaffUser(db.Model):
    __tablename__ = "staff_users"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint("length(username) >= 3", name="ck_staff_users_username"),
    )
