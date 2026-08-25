from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class MaysonIntegrations(Base):
    __tablename__ = "mayson_integrations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider = Column(String, nullable=True)
    access_token = Column(String, nullable=True)
    token_type = Column(String, nullable=True)
    refresh_token = Column(String, nullable=True)
    expires_in = Column(Integer, nullable=True)
    expires_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    scope = Column(String, nullable=True)
    token_metadata = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    connected_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RazorpayPayments(Base):
    __tablename__ = "razorpay_payments"

    id = Column(String, primary_key=True)
    order_id = Column(String)
    payment_id = Column(String, nullable=True)
    amount = Column(Integer, nullable=True)
    currency = Column(String, nullable=True)
    status = Column(String)
    plan_id = Column(String, nullable=True)
    environment = Column(String, nullable=True)
    raw_payload = Column(String, nullable=True)
    time_created = Column(String, nullable=True)
    time_updated = Column(String, nullable=True)


class RazorpayPlans(Base):
    __tablename__ = "razorpay_plans"

    id = Column(String, primary_key=True)
    plan_id = Column(String)
    plan_name = Column(String)
    amount = Column(Integer)
    currency = Column(String)
    period = Column(String)
    interval = Column(Integer)
    environment = Column(String)
    is_active = Column(Boolean)
    raw_response = Column(String, nullable=True)
    time_created = Column(String, nullable=True)
    time_updated = Column(String, nullable=True)


class RazorpaySubscriptions(Base):
    __tablename__ = "razorpay_subscriptions"

    id = Column(String, primary_key=True)
    subscription_id = Column(String)
    plan_id = Column(String)
    status = Column(String)
    total_count = Column(Integer, nullable=True)
    paid_count = Column(Integer, nullable=True)
    remaining_count = Column(Integer, nullable=True)
    customer_notify = Column(Integer, nullable=True)
    charge_at = Column(Integer, nullable=True)
    current_start = Column(Integer, nullable=True)
    current_end = Column(Integer, nullable=True)
    environment = Column(String, nullable=True)
    raw_payload = Column(String, nullable=True)
    time_created = Column(String, nullable=True)
    time_updated = Column(String, nullable=True)


class ShopOrderItems(Base):
    __tablename__ = "shop_order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, nullable=True)
    product_id = Column(Integer, nullable=True)
    item_quantity = Column(Integer, nullable=True)
    item_unit_price = Column(Float, nullable=True)


class ShopOrders(Base):
    __tablename__ = "shop_orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_name = Column(String, nullable=True)
    customer_email = Column(String, nullable=True)
    shipping_address = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    order_total_amount = Column(Float, nullable=True)
    order_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ShopProducts(Base):
    __tablename__ = "shop_products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String, nullable=True)
    product_description = Column(String, nullable=True)
    product_price = Column(Float, nullable=True)
    product_image_url = Column(String, nullable=True)
    product_category = Column(String, nullable=True)
    stock_quantity = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


