from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, Query, Form, File
from sqlalchemy.orm import Session
from typing import List, Annotated, Optional
import service, models, schemas
from database import SessionLocal
from middleware.application_middleware import default_dependency, razorpay_integration_razorpay_integration_group_dependency, notion_integration_platform_notion_integration_group_dependency


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.put('/integration/notion/append-block-children')
async def put_integration_notion_append_block_children(request: Request, raw_data: schemas.PutIntegrationNotionAppendBlockChildren, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_append_block_children(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/create-page')
async def post_integration_notion_create_page(request: Request, raw_data: schemas.PostIntegrationNotionCreatePage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_create_page(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/page-markdown')
async def get_integration_notion_page_markdown(request: Request, query: schemas.GetIntegrationNotionPageMarkdownQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_page_markdown(request, db, query.page_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-page')
async def get_integration_notion_retrieve_page(request: Request, query: schemas.GetIntegrationNotionRetrievePageQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_page(request, db, query.page_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/modify-page')
async def put_integration_notion_modify_page(request: Request, raw_data: schemas.PutIntegrationNotionModifyPage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_modify_page(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-property')
async def get_integration_notion_retrieve_property(request: Request, query: schemas.GetIntegrationNotionRetrievePropertyQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_property(request, db, query.page_id, query.property_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-page-markdown')
async def put_integration_notion_update_page_markdown(request: Request, raw_data: schemas.PutIntegrationNotionUpdatePageMarkdown, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_page_markdown(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-block')
async def get_integration_notion_retrieve_block(request: Request, query: schemas.GetIntegrationNotionRetrieveBlockQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_block(request, db, query.block_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-block')
async def put_integration_notion_update_block(request: Request, raw_data: schemas.PutIntegrationNotionUpdateBlock, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_block(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-block-children')
async def get_integration_notion_retrieve_block_children(request: Request, query: schemas.GetIntegrationNotionRetrieveBlockChildrenQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_block_children(request, db, query.block_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/integration/notion/delete-block')
async def delete_integration_notion_delete_block(request: Request, query: schemas.DeleteIntegrationNotionDeleteBlockQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_integration_notion_delete_block(request, db, query.block_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/search-page')
async def post_integration_notion_search_page(request: Request, raw_data: schemas.PostIntegrationNotionSearchPage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_search_page(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/razorpay_integration/webhook')
async def post_razorpay_integration_webhook(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_razorpay_integration_webhook(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/razorpay_integration/create-order')
async def post_razorpay_integration_create_order(request: Request, raw_data: schemas.PostRazorpayIntegrationCreateOrder, db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_razorpay_integration_create_order(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/razorpay_integration/verify')
async def post_razorpay_integration_verify(request: Request, raw_data: schemas.PostRazorpayIntegrationVerify, db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_razorpay_integration_verify(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/razorpay_integration/payments/id')
async def get_razorpay_integration_payments_id(request: Request, query: schemas.GetRazorpayIntegrationPaymentsIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_razorpay_integration_payments_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/razorpay_integration/plans')
async def get_razorpay_integration_plans(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_razorpay_integration_plans(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/razorpay_integration/subscriptions')
async def post_razorpay_integration_subscriptions(request: Request, raw_data: schemas.PostRazorpayIntegrationSubscriptions, db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_razorpay_integration_subscriptions(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/razorpay_integration/subscriptions/subscription_id')
async def get_razorpay_integration_subscriptions_subscription_id(request: Request, query: schemas.GetRazorpayIntegrationSubscriptionsSubscriptionIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_razorpay_integration_subscriptions_subscription_id(request, db, query.subscription_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/razorpay_integration/subscriptions/subscription_id/cancel')
async def post_razorpay_integration_subscriptions_subscription_id_cancel(request: Request, raw_data: schemas.PostRazorpayIntegrationSubscriptionsSubscriptionIdCancel, query: schemas.PostRazorpayIntegrationSubscriptionsSubscriptionIdCancelQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_razorpay_integration_subscriptions_subscription_id_cancel(request, db, raw_data, query.subscription_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/razorpay_integration/subscriptions/subscription_id')
async def delete_razorpay_integration_subscriptions_subscription_id(request: Request, query: schemas.DeleteRazorpayIntegrationSubscriptionsSubscriptionIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(razorpay_integration_razorpay_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_razorpay_integration_subscriptions_subscription_id(request, db, query.subscription_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/users/')
async def get_users(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_users(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/profiles/')
async def get_profiles(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_profiles(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/profiles/id/')
async def get_profiles_id(request: Request, query: schemas.GetProfilesIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_profiles_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/profiles/')
async def post_profiles(request: Request, raw_data: schemas.PostProfiles, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.post_profiles(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/profiles/id/')
async def put_profiles_id(request: Request, raw_data: schemas.PutProfilesId, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.put_profiles_id(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/profiles/id/')
async def delete_profiles_id(request: Request, query: schemas.DeleteProfilesIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_profiles_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/users/id/')
async def get_users_id(request: Request, query: schemas.GetUsersIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_users_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/users/')
async def post_users(request: Request, raw_data: schemas.PostUsers, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.post_users(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/users/id/')
async def put_users_id(request: Request, raw_data: schemas.PutUsersId, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.put_users_id(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/users/id/')
async def delete_users_id(request: Request, query: schemas.DeleteUsersIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_users_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

