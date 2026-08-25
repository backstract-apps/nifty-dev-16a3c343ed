from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def put_integration_notion_append_block_children(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionAppendBlockChildren,
):
    block_id: str = raw_data.block_id
    content: str = raw_data.content

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {
            "children": [
                {
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": content}}]},
                }
            ]
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/blocks/{block_id}/children",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_create_page(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionCreatePage,
):
    page_title: str = raw_data.page_title

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {
            "parent": {"workspace": True},
            "properties": {
                "title": [{"type": "text", "text": {"content": page_title}}]
            },
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.notion.com/v1/pages", headers=headers, json=body
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_page_markdown(
    request: Request,
    db: Session,
    page_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/pages/{page_id}/markdown", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_page(
    request: Request,
    db: Session,
    page_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/pages/{page_id}", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_modify_page(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionModifyPage,
):
    page_id: str = raw_data.page_id
    content: str = raw_data.content

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {"properties": {"Name": {"title": [{"text": {"content": content}}]}}}
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/pages/{page_id}", headers=headers, json=body
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_property(
    request: Request,
    db: Session,
    page_id: str,
    property_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/pages/{page_id}/properties/{property_id}",
                headers=headers,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_page_markdown(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionUpdatePageMarkdown,
):
    page_id: str = raw_data.page_id
    old_string: str = raw_data.old_string
    new_string: str = raw_data.new_string

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {
            "type": "update_content",
            "update_content": {
                "content_updates": [{"old_str": old_string, "new_str": new_string}]
            },
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/pages/{page_id}/markdown",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_block(
    request: Request,
    db: Session,
    block_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/blocks/{block_id}", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_block(
    request: Request,
    db: Session,
    raw_data: schemas.PutIntegrationNotionUpdateBlock,
):
    block_id: str = raw_data.block_id
    content: str = raw_data.content

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        body = {"paragraph": {"rich_text": [{"text": {"content": content}}]}}
        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.patch(
                f"https://api.notion.com/v1/blocks/{block_id}",
                headers=headers,
                json=body,
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_block_children(
    request: Request,
    db: Session,
    block_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.notion.com/v1/blocks/{block_id}/children", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def delete_integration_notion_delete_block(
    request: Request,
    db: Session,
    block_id: str,
):

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {"Authorization": f"Bearer {token}", "Notion-Version": "2026-03-11"}
        async with httpx.AsyncClient() as client:
            apiResponse = await client.delete(
                f"https://api.notion.com/v1/blocks/{block_id}", headers=headers
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_search_page(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationNotionSearchPage,
):
    search_term: str = raw_data.search_term

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _notion_ns = (
            getattr(_integration_ns, "notion", None) if _integration_ns else None
        )
        token = getattr(_notion_ns, "token", None) if _notion_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Notion integration is not connected"
            )

        import httpx

        headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2026-03-11",
            "Content-Type": "application/json",
        }
        payload = {
            "query": search_term,
            "filter": {"property": "object", "value": "page"},
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.notion.com/v1/search", headers=headers, json=payload
            )
        notion_response = apiResponse.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_razorpay_integration_webhook(
    request: Request,
    db: Session,
):
    x_razorpay_signature: str = request.headers.get("x-razorpay-signature")

    # Verify X-Razorpay-Signature and upsert payment/subscription rows in user DB. Public route — no app JWT required.

    try:
        import hmac
        import hashlib
        import json as _json
        import uuid
        from datetime import datetime
        from sqlalchemy import text
        from database import SessionLocal

        # Read raw body for signature verification
        raw_body = await request.body()
        sig_header = request.headers.get("x-razorpay-signature", "")

        # Load webhook_secret from mayson_integrations
        db = SessionLocal()
        try:
            _row = db.execute(
                text(
                    "SELECT token_metadata FROM mayson_integrations WHERE provider='razorpay' AND is_active=true ORDER BY updated_at DESC LIMIT 1"
                )
            ).fetchone()
            _meta = _json.loads(_row[0]) if _row and _row[0] else {}
        except Exception:
            _meta = {}
        finally:
            db.close()

        webhook_secret = _meta.get("webhook_secret", "")

        # Verify signature if secret configured
        if webhook_secret and sig_header:
            computed = hmac.new(
                webhook_secret.encode(), raw_body, hashlib.sha256
            ).hexdigest()
            if not hmac.compare_digest(computed, sig_header):
                raise HTTPException(status_code=400, detail="Invalid webhook signature")

        payload = _json.loads(raw_body)
        event = payload.get("event", "")
        payment_entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
        subscription_entity = (
            payload.get("payload", {}).get("subscription", {}).get("entity", {})
        )

        payment_id = payment_entity.get("id")
        order_id = payment_entity.get("order_id")
        amount = payment_entity.get("amount")
        currency = payment_entity.get("currency", "INR")

        status_map = {
            "payment.authorized": "authorized",
            "payment.captured": "paid",
            "payment.failed": "failed",
        }
        subscription_status_map = {
            "subscription.authenticated": "authenticated",
            "subscription.activated": "active",
            "subscription.charged": "active",
            "subscription.pending": "pending",
            "subscription.paused": "paused",
            "subscription.halted": "halted",
            "subscription.cancelled": "cancelled",
            "subscription.completed": "completed",
        }
        new_payment_status = status_map.get(event, "unknown")
        new_subscription_status = subscription_status_map.get(
            event, subscription_entity.get("status", "unknown")
        )
        now_str = datetime.utcnow().isoformat()

        db2 = SessionLocal()
        try:
            # Ensure tables exist in case migrations were skipped
            db2.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS razorpay_payments ("
                    "id TEXT PRIMARY KEY, order_id TEXT UNIQUE NOT NULL, payment_id TEXT, amount INTEGER, currency TEXT, "
                    "status TEXT NOT NULL DEFAULT 'created', plan_id TEXT, environment TEXT, raw_payload TEXT, time_created TEXT, time_updated TEXT)"
                )
            )
            db2.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS razorpay_subscriptions ("
                    "id TEXT PRIMARY KEY, subscription_id TEXT UNIQUE NOT NULL, plan_id TEXT NOT NULL, status TEXT NOT NULL, "
                    "total_count INTEGER, paid_count INTEGER, remaining_count INTEGER, customer_notify INTEGER, charge_at INTEGER, "
                    "current_start INTEGER, current_end INTEGER, environment TEXT, raw_payload TEXT, time_created TEXT, time_updated TEXT)"
                )
            )

            if order_id and payment_id:
                db2.execute(
                    text(
                        "INSERT INTO razorpay_payments (id, order_id, payment_id, amount, currency, status, environment, raw_payload, time_created, time_updated) "
                        "VALUES (:id, :order_id, :payment_id, :amount, :currency, :status, :env, :raw, :now, :now) "
                        "ON CONFLICT (order_id) DO UPDATE SET payment_id = EXCLUDED.payment_id, status = EXCLUDED.status, raw_payload = EXCLUDED.raw_payload, time_updated = EXCLUDED.time_updated"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "order_id": order_id,
                        "payment_id": payment_id,
                        "amount": amount,
                        "currency": currency,
                        "status": new_payment_status,
                        "env": _meta.get("environment", "test"),
                        "raw": _json.dumps(payment_entity),
                        "now": now_str,
                    },
                )

            subscription_id = subscription_entity.get("id")
            if subscription_id:
                db2.execute(
                    text(
                        "INSERT INTO razorpay_subscriptions (id, subscription_id, plan_id, status, total_count, paid_count, remaining_count, customer_notify, charge_at, current_start, current_end, environment, raw_payload, time_created, time_updated) "
                        "VALUES (:id, :subscription_id, :plan_id, :status, :total_count, :paid_count, :remaining_count, :customer_notify, :charge_at, :current_start, :current_end, :environment, :raw_payload, :now, :now) "
                        "ON CONFLICT (subscription_id) DO UPDATE SET status = EXCLUDED.status, paid_count = EXCLUDED.paid_count, remaining_count = EXCLUDED.remaining_count, charge_at = EXCLUDED.charge_at, current_start = EXCLUDED.current_start, current_end = EXCLUDED.current_end, raw_payload = EXCLUDED.raw_payload, time_updated = EXCLUDED.time_updated"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "subscription_id": subscription_id,
                        "plan_id": subscription_entity.get("plan_id") or "unknown",
                        "status": new_subscription_status,
                        "total_count": subscription_entity.get("total_count"),
                        "paid_count": subscription_entity.get("paid_count"),
                        "remaining_count": subscription_entity.get("remaining_count"),
                        "customer_notify": subscription_entity.get("customer_notify"),
                        "charge_at": subscription_entity.get("charge_at"),
                        "current_start": subscription_entity.get("current_start"),
                        "current_end": subscription_entity.get("current_end"),
                        "environment": _meta.get("environment", "test"),
                        "raw_payload": _json.dumps(subscription_entity),
                        "now": now_str,
                    },
                )

            db2.commit()
        except Exception:
            pass
        finally:
            db2.close()

        razorpay_response = {
            "received": True,
            "event": event,
            "payment_id": payment_id,
            "subscription_id": subscription_entity.get("id"),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Webhook received and processed.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def post_razorpay_integration_create_order(
    request: Request,
    db: Session,
    raw_data: schemas.PostRazorpayIntegrationCreateOrder,
):
    amount: Union[int, float] = raw_data.amount
    currency: str = raw_data.currency
    receipt: str = raw_data.receipt

    # Create a Razorpay order and persist order_id in user DB razorpay_payments

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _rzp_ns = (
            getattr(_integration_ns, "razorpay", None) if _integration_ns else None
        )
        token = getattr(_rzp_ns, "token", None) if _rzp_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Razorpay integration is not connected"
            )

        try:
            _amount = int(amount)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="amount must be an integer")
        if _amount < 1:
            raise HTTPException(status_code=400, detail="amount must be 1 or greater")
        amount = _amount

        import httpx
        import uuid
        from datetime import datetime
        from sqlalchemy import text
        from database import SessionLocal

        body = {
            "amount": amount,
            "currency": currency,
            "receipt": receipt or str(uuid.uuid4())[:20],
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.razorpay.com/v1/orders", headers=headers, json=body
            )
        if apiResponse.status_code not in (200, 201):
            raise HTTPException(
                status_code=apiResponse.status_code, detail=apiResponse.text
            )
        razorpay_response = apiResponse.json()
        order_id = razorpay_response.get("id")

        if order_id:
            db = SessionLocal()
            try:
                db.execute(
                    text(
                        "CREATE TABLE IF NOT EXISTS razorpay_payments ("
                        "id TEXT PRIMARY KEY, order_id TEXT UNIQUE NOT NULL, payment_id TEXT, "
                        "amount INTEGER, currency TEXT, status TEXT NOT NULL DEFAULT 'created', "
                        "plan_id TEXT, environment TEXT, raw_payload TEXT, time_created TEXT, time_updated TEXT)"
                    )
                )
                now_str = datetime.utcnow().isoformat()
                db.execute(
                    text(
                        "INSERT INTO razorpay_payments (id, order_id, amount, currency, status, environment, time_created, time_updated) "
                        "VALUES (:id, :order_id, :amount, :currency, 'created', :env, :now, :now) "
                        "ON CONFLICT (order_id) DO NOTHING"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "order_id": order_id,
                        "amount": amount,
                        "currency": currency,
                        "env": getattr(_rzp_ns, "environment", "test"),
                        "now": now_str,
                    },
                )
                db.commit()
            except Exception:
                pass
            finally:
                db.close()

        razorpay_response["public_token"] = getattr(_rzp_ns, "public_token", None)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Order created. Use order_id and public_token in Razorpay Checkout.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def post_razorpay_integration_verify(
    request: Request,
    db: Session,
    raw_data: schemas.PostRazorpayIntegrationVerify,
):
    razorpay_order_id: str = raw_data.razorpay_order_id
    razorpay_payment_id: str = raw_data.razorpay_payment_id

    # Verify payment via Razorpay API (OAuth) and update payment row in user DB

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _rzp_ns = (
            getattr(_integration_ns, "razorpay", None) if _integration_ns else None
        )
        token = getattr(_rzp_ns, "token", None) if _rzp_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Razorpay integration is not connected"
            )

        import httpx
        from datetime import datetime
        from sqlalchemy import text
        from database import SessionLocal

        async with httpx.AsyncClient() as client:
            apiResponse = await client.get(
                f"https://api.razorpay.com/v1/payments/{razorpay_payment_id}",
                headers={"Authorization": f"Bearer {token}"},
            )
        if apiResponse.status_code != 200:
            raise HTTPException(status_code=400, detail="Payment not found or invalid")

        payment = apiResponse.json()
        if payment.get("order_id") != razorpay_order_id:
            raise HTTPException(status_code=400, detail="Payment order_id mismatch")

        if payment.get("status") not in ("captured", "authorized"):
            raise HTTPException(
                status_code=400,
                detail=f"Payment not successful: {payment.get('status')}",
            )

        now_str = datetime.utcnow().isoformat()
        db = SessionLocal()
        try:
            db.execute(
                text(
                    "UPDATE razorpay_payments SET payment_id = :payment_id, status = 'paid', time_updated = :now "
                    "WHERE order_id = :order_id"
                ),
                {
                    "payment_id": razorpay_payment_id,
                    "now": now_str,
                    "order_id": razorpay_order_id,
                },
            )
            db.commit()
        except Exception:
            pass
        finally:
            db.close()

        razorpay_response = {
            "verified": True,
            "order_id": razorpay_order_id,
            "payment_id": razorpay_payment_id,
            "status": payment.get("status"),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Payment verified and recorded.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def get_razorpay_integration_payments_id(
    request: Request,
    db: Session,
    id: str,
):

    # Fetch payment row from user DB razorpay_payments by order_id or payment_id

    try:
        from sqlalchemy import text
        from database import SessionLocal

        db = SessionLocal()
        try:
            row = db.execute(
                text(
                    "SELECT id, order_id, payment_id, amount, currency, status, plan_id, environment, time_created "
                    "FROM razorpay_payments "
                    "WHERE order_id = :id OR payment_id = :id "
                    "ORDER BY time_created DESC LIMIT 1"
                ),
                {"id": id},
            ).fetchone()
        except Exception:
            row = None
        finally:
            db.close()

        if not row:
            raise HTTPException(status_code=404, detail=f"Payment {id} not found")

        razorpay_response = {
            "id": row[0],
            "order_id": row[1],
            "payment_id": row[2],
            "amount": row[3],
            "currency": row[4],
            "status": row[5],
            "plan_id": row[6],
            "environment": row[7],
            "time_created": str(row[8]) if row[8] else None,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Payment status retrieved.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def get_razorpay_integration_plans(
    request: Request,
    db: Session,
):

    # Read razorpay_plans from user DB. Read-only — plan create/import is done via Studio platform APIs.

    try:
        from sqlalchemy import text
        from database import SessionLocal

        db = SessionLocal()
        try:
            rows = db.execute(
                text(
                    "SELECT id, plan_id, plan_name, amount, currency, period, interval, environment, is_active, time_created "
                    "FROM razorpay_plans "
                    "WHERE is_active = true "
                    "ORDER BY time_created DESC"
                )
            ).fetchall()
        except Exception:
            rows = []
        finally:
            db.close()

        plans = [
            {
                "id": r[0],
                "plan_id": r[1],
                "plan_name": r[2],
                "amount": r[3],
                "currency": r[4],
                "period": r[5],
                "interval": r[6],
                "environment": r[7],
                "is_active": r[8],
                "time_created": str(r[9]) if r[9] else None,
            }
            for r in rows
        ]
        razorpay_response = {"plans": plans, "count": len(plans)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Plans retrieved from user DB.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def post_razorpay_integration_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostRazorpayIntegrationSubscriptions,
):
    plan_id: str = raw_data.plan_id
    total_count: Union[int, float] = raw_data.total_count
    quantity: Union[int, float] = raw_data.quantity
    customer_notify: bool = raw_data.customer_notify
    start_at: Union[int, float] = raw_data.start_at
    success_url: str = raw_data.success_url

    # Create subscription in Razorpay and persist status to user DB. Optional success_url is echoed for Checkout callback_url (not used by Razorpay create-subscription itself).

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _rzp_ns = (
            getattr(_integration_ns, "razorpay", None) if _integration_ns else None
        )
        token = getattr(_rzp_ns, "token", None) if _rzp_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Razorpay integration is not connected"
            )

        import httpx
        import uuid
        import json as _json
        from datetime import datetime
        from sqlalchemy import text
        from database import SessionLocal

        _success_url = (success_url or "").strip() if success_url is not None else ""

        payload = {
            "plan_id": plan_id,
            "total_count": total_count,
        }
        if quantity is not None:
            payload["quantity"] = quantity
        if customer_notify is not None:
            payload["customer_notify"] = 1 if customer_notify else 0
        if start_at is not None:
            payload["start_at"] = start_at
        if _success_url:
            payload["notes"] = {"success_url": _success_url}

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                "https://api.razorpay.com/v1/subscriptions",
                headers=headers,
                json=payload,
            )
        if apiResponse.status_code not in (200, 201):
            raise HTTPException(
                status_code=apiResponse.status_code, detail=apiResponse.text
            )

        subscription = apiResponse.json()
        subscription_id = subscription.get("id")
        now_str = datetime.utcnow().isoformat()

        db = SessionLocal()
        try:
            db.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS razorpay_subscriptions ("
                    "id TEXT PRIMARY KEY, subscription_id TEXT UNIQUE NOT NULL, plan_id TEXT NOT NULL, "
                    "status TEXT NOT NULL, total_count INTEGER, paid_count INTEGER, remaining_count INTEGER, "
                    "customer_notify INTEGER, charge_at INTEGER, current_start INTEGER, current_end INTEGER, "
                    "environment TEXT, raw_payload TEXT, time_created TEXT, time_updated TEXT)"
                )
            )
            if subscription_id:
                db.execute(
                    text(
                        "INSERT INTO razorpay_subscriptions (id, subscription_id, plan_id, status, total_count, paid_count, remaining_count, customer_notify, charge_at, current_start, current_end, environment, raw_payload, time_created, time_updated) "
                        "VALUES (:id, :subscription_id, :plan_id, :status, :total_count, :paid_count, :remaining_count, :customer_notify, :charge_at, :current_start, :current_end, :environment, :raw_payload, :now, :now) "
                        "ON CONFLICT (subscription_id) DO UPDATE SET status = excluded.status, paid_count = excluded.paid_count, remaining_count = excluded.remaining_count, charge_at = excluded.charge_at, current_start = excluded.current_start, current_end = excluded.current_end, raw_payload = excluded.raw_payload, time_updated = excluded.time_updated"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "subscription_id": subscription_id,
                        "plan_id": subscription.get("plan_id") or plan_id,
                        "status": subscription.get("status") or "created",
                        "total_count": subscription.get("total_count"),
                        "paid_count": subscription.get("paid_count"),
                        "remaining_count": subscription.get("remaining_count"),
                        "customer_notify": subscription.get("customer_notify"),
                        "charge_at": subscription.get("charge_at"),
                        "current_start": subscription.get("current_start"),
                        "current_end": subscription.get("current_end"),
                        "environment": getattr(_rzp_ns, "environment", "test"),
                        "raw_payload": _json.dumps(subscription),
                        "now": now_str,
                    },
                )
            db.commit()
        except Exception:
            pass
        finally:
            db.close()

        razorpay_response = {
            "subscription_id": subscription_id,
            "status": subscription.get("status"),
            "plan_id": subscription.get("plan_id") or plan_id,
            "success_url": _success_url or None,
            "subscription": subscription,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Subscription created in Razorpay.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def get_razorpay_integration_subscriptions_subscription_id(
    request: Request,
    db: Session,
    subscription_id: str,
):

    # Fetch subscription status from user DB by subscription_id

    try:
        from sqlalchemy import text
        from database import SessionLocal

        db = SessionLocal()
        try:
            row = db.execute(
                text(
                    "SELECT subscription_id, plan_id, status, total_count, paid_count, remaining_count, customer_notify, charge_at, current_start, current_end, environment, time_created, time_updated "
                    "FROM razorpay_subscriptions "
                    "WHERE subscription_id = :subscription_id "
                    "ORDER BY time_updated DESC LIMIT 1"
                ),
                {"subscription_id": subscription_id},
            ).fetchone()
        except Exception:
            row = None
        finally:
            db.close()

        if not row:
            raise HTTPException(
                status_code=404, detail=f"Subscription {subscription_id} not found"
            )

        razorpay_response = {
            "subscription_id": row[0],
            "plan_id": row[1],
            "status": row[2],
            "total_count": row[3],
            "paid_count": row[4],
            "remaining_count": row[5],
            "customer_notify": row[6],
            "charge_at": row[7],
            "current_start": row[8],
            "current_end": row[9],
            "environment": row[10],
            "time_created": str(row[11]) if row[11] else None,
            "time_updated": str(row[12]) if row[12] else None,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Subscription status retrieved.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def post_razorpay_integration_subscriptions_subscription_id_cancel(
    request: Request,
    db: Session,
    raw_data: schemas.PostRazorpayIntegrationSubscriptionsSubscriptionIdCancel,
    subscription_id: str,
):
    cancel_at_cycle_end: bool = raw_data.cancel_at_cycle_end

    # Cancel subscription in Razorpay and sync cancelled status in user DB

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _rzp_ns = (
            getattr(_integration_ns, "razorpay", None) if _integration_ns else None
        )
        token = getattr(_rzp_ns, "token", None) if _rzp_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Razorpay integration is not connected"
            )

        import httpx
        import json as _json
        from datetime import datetime
        from sqlalchemy import text
        from database import SessionLocal

        request_body = {}
        if cancel_at_cycle_end is not None:
            request_body["cancel_at_cycle_end"] = bool(cancel_at_cycle_end)

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient() as client:
            apiResponse = await client.post(
                f"https://api.razorpay.com/v1/subscriptions/{subscription_id}/cancel",
                headers=headers,
                json=request_body,
            )
        if apiResponse.status_code not in (200, 201):
            raise HTTPException(
                status_code=apiResponse.status_code, detail=apiResponse.text
            )

        subscription = apiResponse.json()
        now_str = datetime.utcnow().isoformat()

        db = SessionLocal()
        try:
            db.execute(
                text(
                    "UPDATE razorpay_subscriptions "
                    "SET status = :status, charge_at = :charge_at, current_start = :current_start, current_end = :current_end, raw_payload = :raw_payload, time_updated = :now "
                    "WHERE subscription_id = :subscription_id"
                ),
                {
                    "status": subscription.get("status") or "cancelled",
                    "charge_at": subscription.get("charge_at"),
                    "current_start": subscription.get("current_start"),
                    "current_end": subscription.get("current_end"),
                    "raw_payload": _json.dumps(subscription),
                    "now": now_str,
                    "subscription_id": subscription_id,
                },
            )
            db.commit()
        except Exception:
            pass
        finally:
            db.close()

        razorpay_response = {
            "subscription_id": subscription_id,
            "status": subscription.get("status") or "cancelled",
            "subscription": subscription,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Subscription cancelled.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def delete_razorpay_integration_subscriptions_subscription_id(
    request: Request,
    db: Session,
    subscription_id: str,
):

    # Delete subscription row from user DB only; no Razorpay API call

    try:
        from sqlalchemy import text
        from database import SessionLocal

        db = SessionLocal()
        try:
            row = db.execute(
                text(
                    "SELECT subscription_id FROM razorpay_subscriptions WHERE subscription_id = :subscription_id LIMIT 1"
                ),
                {"subscription_id": subscription_id},
            ).fetchone()
            if not row:
                raise HTTPException(
                    status_code=404, detail=f"Subscription {subscription_id} not found"
                )

            db.execute(
                text(
                    "DELETE FROM razorpay_subscriptions WHERE subscription_id = :subscription_id"
                ),
                {"subscription_id": subscription_id},
            )
            db.commit()
        finally:
            db.close()

        razorpay_response = {
            "subscription_id": subscription_id,
            "deleted": True,
            "db_only": True,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Subscription deleted from user DB.",
        "data": {"razorpay_response": razorpay_response},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
