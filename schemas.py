from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class MaysonIntegrations(BaseModel):
    provider: Optional[str]=None
    access_token: Optional[str]=None
    token_type: Optional[str]=None
    refresh_token: Optional[str]=None
    expires_in: Optional[Union[int, float]]=None
    expires_at: Optional[Any]=None
    scope: Optional[str]=None
    token_metadata: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    connected_at: Optional[Any]=None
    updated_at: Optional[Any]=None


class ReadMaysonIntegrations(BaseModel):
    provider: Optional[str]=None
    access_token: Optional[str]=None
    token_type: Optional[str]=None
    refresh_token: Optional[str]=None
    expires_in: Optional[Union[int, float]]=None
    expires_at: Optional[Any]=None
    scope: Optional[str]=None
    token_metadata: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    connected_at: Optional[Any]=None
    updated_at: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RazorpayPayments(BaseModel):
    id: str
    order_id: str
    payment_id: Optional[str]=None
    amount: Optional[Union[int, float]]=None
    currency: Optional[str]=None
    status: str
    plan_id: Optional[str]=None
    environment: Optional[str]=None
    raw_payload: Optional[str]=None
    time_created: Optional[str]=None
    time_updated: Optional[str]=None


class ReadRazorpayPayments(BaseModel):
    id: str
    order_id: str
    payment_id: Optional[str]=None
    amount: Optional[Union[int, float]]=None
    currency: Optional[str]=None
    status: str
    plan_id: Optional[str]=None
    environment: Optional[str]=None
    raw_payload: Optional[str]=None
    time_created: Optional[str]=None
    time_updated: Optional[str]=None
    class Config:
        from_attributes = True


class RazorpayPlans(BaseModel):
    id: str
    plan_id: str
    plan_name: str
    amount: int
    currency: str
    period: str
    interval: int
    environment: str
    is_active: bool
    raw_response: Optional[str]=None
    time_created: Optional[str]=None
    time_updated: Optional[str]=None


class ReadRazorpayPlans(BaseModel):
    id: str
    plan_id: str
    plan_name: str
    amount: int
    currency: str
    period: str
    interval: int
    environment: str
    is_active: bool
    raw_response: Optional[str]=None
    time_created: Optional[str]=None
    time_updated: Optional[str]=None
    class Config:
        from_attributes = True


class RazorpaySubscriptions(BaseModel):
    id: str
    subscription_id: str
    plan_id: str
    status: str
    total_count: Optional[Union[int, float]]=None
    paid_count: Optional[Union[int, float]]=None
    remaining_count: Optional[Union[int, float]]=None
    customer_notify: Optional[Union[int, float]]=None
    charge_at: Optional[Union[int, float]]=None
    current_start: Optional[Union[int, float]]=None
    current_end: Optional[Union[int, float]]=None
    environment: Optional[str]=None
    raw_payload: Optional[str]=None
    time_created: Optional[str]=None
    time_updated: Optional[str]=None


class ReadRazorpaySubscriptions(BaseModel):
    id: str
    subscription_id: str
    plan_id: str
    status: str
    total_count: Optional[Union[int, float]]=None
    paid_count: Optional[Union[int, float]]=None
    remaining_count: Optional[Union[int, float]]=None
    customer_notify: Optional[Union[int, float]]=None
    charge_at: Optional[Union[int, float]]=None
    current_start: Optional[Union[int, float]]=None
    current_end: Optional[Union[int, float]]=None
    environment: Optional[str]=None
    raw_payload: Optional[str]=None
    time_created: Optional[str]=None
    time_updated: Optional[str]=None
    class Config:
        from_attributes = True


class ShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    item_quantity: Optional[Union[int, float]]=None
    item_unit_price: Optional[Any]=None


class ReadShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    item_quantity: Optional[Union[int, float]]=None
    item_unit_price: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopOrders(BaseModel):
    customer_name: Optional[str]=None
    customer_email: Optional[str]=None
    shipping_address: Optional[str]=None
    payment_method: Optional[str]=None
    order_total_amount: Optional[Any]=None
    order_status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadShopOrders(BaseModel):
    customer_name: Optional[str]=None
    customer_email: Optional[str]=None
    shipping_address: Optional[str]=None
    payment_method: Optional[str]=None
    order_total_amount: Optional[Any]=None
    order_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopProducts(BaseModel):
    product_name: Optional[str]=None
    product_description: Optional[str]=None
    product_price: Optional[Any]=None
    product_image_url: Optional[str]=None
    product_category: Optional[str]=None
    stock_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadShopProducts(BaseModel):
    product_name: Optional[str]=None
    product_description: Optional[str]=None
    product_price: Optional[Any]=None
    product_image_url: Optional[str]=None
    product_category: Optional[str]=None
    stock_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutIntegrationNotionAppendBlockChildren(BaseModel):
    block_id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PostIntegrationNotionCreatePage(BaseModel):
    page_title: str = Field(..., max_length=255)

    class Config:
        from_attributes = True



class PutIntegrationNotionModifyPage(BaseModel):
    page_id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PutIntegrationNotionUpdatePageMarkdown(BaseModel):
    page_id: str = Field(..., max_length=100)
    old_string: str = Field(..., max_length=2000)
    new_string: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PutIntegrationNotionUpdateBlock(BaseModel):
    block_id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=2000)

    class Config:
        from_attributes = True



class PostIntegrationNotionSearchPage(BaseModel):
    search_term: str = Field(..., max_length=255)

    class Config:
        from_attributes = True



class PostRazorpayIntegrationCreateOrder(BaseModel):
    amount: Union[int, float] = Field(...)

    @field_validator('amount')
    def validate_amount(cls, value: Optional[Union[int, float]]):
        if value is None:
            if False:
                return value
            else:
                raise ValueError("Field 'amount' cannot be None")
        # Ensure re is imported in the generated file
        pattern = r'''^[1-9][0-9]*$'''
        if isinstance(value, str) and not re.match(pattern, value):
            # Use repr() for the regex pattern in the error for clarity
            raise ValueError(f"Field 'amount' does not match regex pattern")
        return value
    currency: str = Field(..., max_length=10)
    receipt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRazorpayIntegrationVerify(BaseModel):
    razorpay_order_id: str = Field(..., max_length=255)
    razorpay_payment_id: str = Field(..., max_length=255)

    class Config:
        from_attributes = True



class PostRazorpayIntegrationSubscriptions(BaseModel):
    plan_id: str = Field(..., max_length=255)
    total_count: Union[int, float] = Field(...)
    quantity: Optional[Union[int, float]]=None
    customer_notify: Optional[bool]=None
    start_at: Optional[Union[int, float]]=None
    success_url: Optional[str]=None

    class Config:
        from_attributes = True



class PostRazorpayIntegrationSubscriptionsSubscriptionIdCancel(BaseModel):
    cancel_at_cycle_end: Optional[bool]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetIntegrationNotionPageMarkdownQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_page_markdown"""
    page_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrievePageQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_page"""
    page_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrievePropertyQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_property"""
    page_id: Optional[str] = Field(None)
    property_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveBlockQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_block"""
    block_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetIntegrationNotionRetrieveBlockChildrenQueryParams(BaseModel):
    """Query parameter validation for get_integration_notion_retrieve_block_children"""
    block_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class DeleteIntegrationNotionDeleteBlockQueryParams(BaseModel):
    """Query parameter validation for delete_integration_notion_delete_block"""
    block_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetRazorpayIntegrationPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_razorpay_integration_payments_id"""
    id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetRazorpayIntegrationSubscriptionsSubscriptionIdQueryParams(BaseModel):
    """Query parameter validation for get_razorpay_integration_subscriptions_subscription_id"""
    subscription_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class PostRazorpayIntegrationSubscriptionsSubscriptionIdCancelQueryParams(BaseModel):
    """Query parameter validation for post_razorpay_integration_subscriptions_subscription_id_cancel"""
    subscription_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class DeleteRazorpayIntegrationSubscriptionsSubscriptionIdQueryParams(BaseModel):
    """Query parameter validation for delete_razorpay_integration_subscriptions_subscription_id"""
    subscription_id: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
