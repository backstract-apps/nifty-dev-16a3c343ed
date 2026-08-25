"""
Auto-generated middleware file
Contains middleware functions and groups defined in the collection
"""

import os
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, List, Dict, Any
import jwt
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from textwrap import dedent


# Middleware: Razorpay Integration Middleware
# Slug: razorpay_integration_middleware
async def razorpay_integration_middleware(request: Request) -> Dict[str, Any]:
    """
    Razorpay Integration Middleware
    Generated from middleware ID: mid_878203dd0ef844fd93039036fee12a8e
    """
    try:
        import logging
        import os
        import json
        import httpx
        from datetime import datetime, timezone, timedelta
        from fastapi import HTTPException
        from sqlalchemy import text
        from database import SessionLocal

        logger = logging.getLogger(__name__)

        PROVIDER = "razorpay"
        INTEGRATION_TABLE = "mayson_integrations"
        EXPIRY_SAFETY_WINDOW_SECONDS = 60
        # Match with `in` so /api/... or /{rpn}/api/... still hit these routes.
        PROTECTED_PREFIXES = ["/razorpay_integration"]
        PUBLIC_PATHS = ["/razorpay_integration/webhook"]

        request_path = request.url.path

        if any(path in request_path for path in PUBLIC_PATHS):
            logger.debug(f"Public Razorpay webhook path: {request_path}")
            return {}

        if not any(prefix in request_path for prefix in PROTECTED_PREFIXES):
            logger.debug(f"Skipping Razorpay middleware for path: {request_path}")
            return {}

        # Partner OAuth credentials — required for token refresh (deployed app env)
        RAZORPAY_TEST_CLIENT_ID = (
            os.getenv("RAZORPAY_OAUTH_CLIENT_ID_TEST")
            or os.getenv("razorpay_oauth_client_id_test")
            or os.getenv("RAZORPAY_PARTNER_TEST_CLIENT_ID")
            or os.getenv("razorpay_partner_test_client_id")
        )
        RAZORPAY_TEST_CLIENT_SECRET = (
            os.getenv("RAZORPAY_OAUTH_CLIENT_SECRET_TEST")
            or os.getenv("razorpay_oauth_client_secret_test")
            or os.getenv("RAZORPAY_PARTNER_TEST_CLIENT_SECRET")
            or os.getenv("razorpay_partner_test_client_secret")
        )
        RAZORPAY_LIVE_CLIENT_ID = (
            os.getenv("RAZORPAY_OAUTH_CLIENT_ID_LIVE")
            or os.getenv("RAZORPAY_OAUTH_CLIENT_ID")
            or os.getenv("razorpay_oauth_client_id_live")
            or os.getenv("razorpay_oauth_client_id")
            or os.getenv("RAZORPAY_PARTNER_LIVE_CLIENT_ID")
            or os.getenv("razorpay_partner_live_client_id")
        )
        RAZORPAY_LIVE_CLIENT_SECRET = (
            os.getenv("RAZORPAY_OAUTH_CLIENT_SECRET_LIVE")
            or os.getenv("RAZORPAY_OAUTH_CLIENT_SECRET")
            or os.getenv("razorpay_oauth_client_secret_live")
            or os.getenv("razorpay_oauth_client_secret")
            or os.getenv("RAZORPAY_PARTNER_LIVE_CLIENT_SECRET")
            or os.getenv("razorpay_partner_live_client_secret")
        )
        RAZORPAY_TOKEN_URL = "https://auth.razorpay.com/token"

        db = SessionLocal()
        try:
            query = text(
                f"SELECT id, access_token, refresh_token, expires_in, expires_at, token_metadata "
                f"FROM {INTEGRATION_TABLE} "
                f"WHERE provider = :provider AND is_active = true "
                f"ORDER BY updated_at DESC LIMIT 1"
            )
            row = db.execute(query, {"provider": PROVIDER}).fetchone()

            if not row:
                raise HTTPException(
                    status_code=401,
                    detail="No active Razorpay integration found. Please connect via Studio.",
                )

            (
                conn_id,
                access_token,
                refresh_token,
                expires_in,
                expires_at,
                token_metadata_raw,
            ) = row

            # Parse metadata
            token_metadata = {}
            if token_metadata_raw:
                try:
                    token_metadata = (
                        json.loads(token_metadata_raw)
                        if isinstance(token_metadata_raw, str)
                        else token_metadata_raw
                    )
                except Exception:
                    pass

            environment = token_metadata.get("environment", "test")
            public_token = token_metadata.get("public_token")
            razorpay_account_id = token_metadata.get("razorpay_account_id")
            webhook_secret = token_metadata.get("webhook_secret")

            # Check expiry and refresh if needed
            now = datetime.now(timezone.utc)
            now_naive = now.replace(tzinfo=None)
            now_naive_str = now_naive.isoformat()

            if expires_at:
                expires_at_dt = (
                    datetime.fromisoformat(expires_at)
                    if isinstance(expires_at, str)
                    else expires_at
                )
                if expires_at_dt.tzinfo is None:
                    expires_at_dt = expires_at_dt.replace(tzinfo=timezone.utc)

                needs_refresh = (
                    now + timedelta(seconds=EXPIRY_SAFETY_WINDOW_SECONDS)
                ) >= expires_at_dt

                if needs_refresh and refresh_token:
                    client_id = (
                        RAZORPAY_LIVE_CLIENT_ID
                        if environment == "live"
                        else RAZORPAY_TEST_CLIENT_ID
                    )
                    client_secret = (
                        RAZORPAY_LIVE_CLIENT_SECRET
                        if environment == "live"
                        else RAZORPAY_TEST_CLIENT_SECRET
                    )

                    if client_id and client_secret:
                        logger.info(
                            f"Refreshing Razorpay access token (id={conn_id}, env={environment})"
                        )
                        try:
                            refresh_response = httpx.post(
                                RAZORPAY_TOKEN_URL,
                                data={
                                    "grant_type": "refresh_token",
                                    "refresh_token": refresh_token,
                                    "client_id": client_id,
                                    "client_secret": client_secret,
                                },
                                headers={
                                    "Accept": "application/json",
                                    "Content-Type": "application/x-www-form-urlencoded",
                                },
                                timeout=15.0,
                            )
                            refresh_response.raise_for_status()
                            new_tokens = refresh_response.json()
                            new_access_token = new_tokens["access_token"]
                            new_refresh_token = new_tokens.get(
                                "refresh_token", refresh_token
                            )
                            new_expires_in = new_tokens.get(
                                "expires_in", expires_in or 3600
                            )
                            new_expires_at = now + timedelta(seconds=new_expires_in)
                            new_public_token = new_tokens.get(
                                "public_token", public_token
                            )

                            updated_metadata = dict(token_metadata)
                            if new_public_token:
                                updated_metadata["public_token"] = new_public_token
                                public_token = new_public_token

                            db.execute(
                                text(
                                    f"UPDATE {INTEGRATION_TABLE} SET is_active = false, updated_at = :now WHERE id = :id"
                                ),
                                {"id": conn_id, "now": now_naive_str},
                            )
                            db.execute(
                                text(
                                    f"INSERT INTO {INTEGRATION_TABLE} "
                                    f"(provider, access_token, token_type, refresh_token, "
                                    f" expires_in, expires_at, scope, token_metadata, is_active, connected_at, updated_at) "
                                    f"VALUES (:provider, :access_token, :token_type, :refresh_token, "
                                    f"        :expires_in, :expires_at, :scope, :token_metadata, true, :now, :now)"
                                ),
                                {
                                    "provider": PROVIDER,
                                    "access_token": new_access_token,
                                    "token_type": "Bearer",
                                    "refresh_token": new_refresh_token,
                                    "expires_in": new_expires_in,
                                    "expires_at": new_expires_at.replace(
                                        tzinfo=None
                                    ).isoformat(),
                                    "scope": None,
                                    "token_metadata": json.dumps(updated_metadata),
                                    "now": now_naive_str,
                                },
                            )
                            db.commit()
                            access_token = new_access_token
                        except Exception as exc:
                            logger.error(f"Razorpay token refresh failed: {exc}")

        except Exception as e:
            logger.exception(str(e))
            raise

        finally:
            db.close()

        # Expose integration state for downstream code blocks
        integration_ns = getattr(request.state, "integration", None)
        if integration_ns is None:
            integration_ns = type("IntegrationState", (), {})()
            request.state.integration = integration_ns

        provider_ns = getattr(integration_ns, PROVIDER, None)
        if provider_ns is None:
            provider_ns = type("RazorpayIntegrationState", (), {})()
            setattr(integration_ns, PROVIDER, provider_ns)

        provider_ns.token = access_token
        provider_ns.public_token = public_token
        provider_ns.environment = environment
        provider_ns.razorpay_account_id = razorpay_account_id
        provider_ns.webhook_secret = webhook_secret

        # Legacy flat aliases
        request.state.integration_token = access_token
        request.state.integration_provider = PROVIDER

        return {
            "integration_token": access_token,
            "public_token": public_token,
            "environment": environment,
            "razorpay_account_id": razorpay_account_id,
            "webhook_secret": webhook_secret,
            "integration_provider": PROVIDER,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: CORS Middleware
# Slug: cors_middleware
async def cors_middleware(request: Request) -> Dict[str, Any]:
    """
    CORS Middleware
    Generated from middleware ID: mid_e15ecf0d237849dd9129a7469c7bd744
    """
    try:

        def setup_cors_middleware(app: FastAPI):
            """
            Setup CORS middleware with configuration from environment variables
            """

            # Get CORS configuration from environment variables
            origins = os.getenv("CORS_ORIGIN", "*").split(",")
            methods = os.getenv("CORS_METHOD", "GET,POST,PUT,DELETE,OPTIONS").split(",")
            allowed_headers = os.getenv("CORS_HEADERS", "*").split(",")
            exposed_headers = (
                os.getenv("CORS_EXPOSED_HEADERS", "").split(",")
                if os.getenv("CORS_EXPOSED_HEADERS")
                else []
            )
            credentials = os.getenv("CORS_CREDENTIALS", "false").lower() == "true"
            max_age = int(os.getenv("CORS_MAX_AGE", "3600"))

            # Add CORS middleware
            app.add_middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_credentials=credentials,
                allow_methods=methods,
                allow_headers=allowed_headers,
                expose_headers=exposed_headers,
                max_age=max_age,
            )

            return app

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Notion Integration Middleware
# Slug: notion_integration_middleware
async def notion_integration_middleware(request: Request) -> Dict[str, Any]:
    """
    Notion Integration Middleware
    Generated from middleware ID: mid_fe2b264dedd3487590b85408ee20196d
    """
    try:
        import logging
        import os
        import json
        import httpx
        from datetime import datetime, timezone, timedelta
        from fastapi import HTTPException
        from sqlalchemy import text
        from database import SessionLocal

        # Configure logging
        logger = logging.getLogger(__name__)

        #  Configuration (env-driven, no user input)
        PROVIDER = "notion"
        PROVIDER_TOKEN_URL = "https://api.notion.com/v1/oauth/token"
        INTEGRATION_TABLE = "mayson_integrations"
        NOTION_API_VERSION = os.getenv("NOTION_API_VERSION", "2026-03-11")
        NOTION_OAUTH_CLIENT_ID = os.getenv("notion_client_id")
        NOTION_OAUTH_CLIENT_SECRET = os.getenv("notion_client_secret")
        EXPIRY_SAFETY_WINDOW_SECONDS = 60  # refresh 60s before actual expiry

        if not NOTION_OAUTH_CLIENT_ID or not NOTION_OAUTH_CLIENT_SECRET:
            raise HTTPException(
                status_code=500,
                detail="Notion OAuth client credentials are not configured",
            )

        # Read the active connection
        db = SessionLocal()
        try:
            query = text(
                f"SELECT id, access_token, refresh_token, expires_in, expires_at "
                f"FROM {INTEGRATION_TABLE} "
                f"WHERE provider = :provider AND is_active = true "
                f"ORDER BY updated_at DESC LIMIT 1"
            )
            row = db.execute(query, {"provider": PROVIDER}).fetchone()

            if not row:
                raise HTTPException(
                    status_code=401,
                    detail=f"No active {PROVIDER} integration found. Please connect.",
                )

            conn_id, access_token, refresh_token, expires_in, expires_at = row

            # Check expiry
            now = datetime.now(timezone.utc)
            now_naive = now.replace(tzinfo=None)
            now_naive_str = now_naive.isoformat()

            expires_at_dt = (
                datetime.fromisoformat(expires_at)
                if isinstance(expires_at, str)
                else expires_at
            )
            if expires_at_dt.tzinfo is None:
                expires_at_dt = expires_at_dt.replace(tzinfo=timezone.utc)

            needs_refresh = (
                now + timedelta(seconds=EXPIRY_SAFETY_WINDOW_SECONDS)
            ) >= expires_at_dt

            if needs_refresh:
                if not refresh_token:
                    raise HTTPException(
                        status_code=401,
                        detail=f"{PROVIDER} access token expired and no refresh_token available. Please reconnect.",
                    )

                # Refresh directly with provider
                logger.info(f"Refreshing {PROVIDER} access token (id={conn_id})")
                try:
                    refresh_response = httpx.post(
                        PROVIDER_TOKEN_URL,
                        json={
                            "grant_type": "refresh_token",
                            "refresh_token": refresh_token,
                        },
                        auth=(NOTION_OAUTH_CLIENT_ID, NOTION_OAUTH_CLIENT_SECRET),
                        headers={"Notion-Version": NOTION_API_VERSION},
                        timeout=15.0,
                    )
                    refresh_response.raise_for_status()
                except httpx.HTTPError as exc:
                    logger.error(f"Failed to refresh {PROVIDER} token: {exc}")
                    raise HTTPException(
                        status_code=502,
                        detail=f"Failed to refresh {PROVIDER} token: {str(exc)}",
                    )

                new_tokens = refresh_response.json()
                new_access_token = new_tokens["access_token"]
                new_refresh_token = new_tokens.get(
                    "refresh_token", refresh_token
                )  # Notion rotates; some don't
                new_token_type = new_tokens.get("token_type", "Bearer")
                new_expires_in = new_tokens.get("expires_in", expires_in or 3600)
                new_expires_at = now + timedelta(seconds=new_expires_in)
                new_scope = new_tokens.get("scope")

                # Deactivate old row
                db.execute(
                    text(
                        f"UPDATE {INTEGRATION_TABLE} "
                        f"SET is_active = false, updated_at = :now "
                        f"WHERE id = :id"
                    ),
                    {"id": conn_id, "now": now_naive_str},
                )

                # Insert new active row
                db.execute(
                    text(
                        f"INSERT INTO {INTEGRATION_TABLE} "
                        f"(provider, access_token, token_type, refresh_token, "
                        f" expires_in, expires_at, scope, token_metadata, is_active, "
                        f" connected_at, updated_at) "
                        f"VALUES (:provider, :access_token, :token_type, :refresh_token, "
                        f"        :expires_in, :expires_at, :scope, :token_metadata, true, "
                        f"        :now, :now)"
                    ),
                    {
                        "provider": PROVIDER,
                        "access_token": new_access_token,
                        "token_type": new_token_type,
                        "refresh_token": new_refresh_token,
                        "expires_in": new_expires_in,
                        "expires_at": new_expires_at.replace(tzinfo=None).isoformat(),
                        "scope": (
                            json.dumps(new_scope) if new_scope is not None else None
                        ),
                        "token_metadata": None,
                        "now": now_naive_str,
                    },
                )
                db.commit()
                access_token = new_access_token

        except Exception as e:
            logger.exception(str(e))

        finally:
            db.close()

        # Expose the valid token for downstream codeBlocks
        # Nested namespace (preferred, supports multiple integrations on one app):
        #   request.state.integration.<provider>.token
        integration_ns = getattr(request.state, "integration", None)
        if integration_ns is None:
            integration_ns = type("IntegrationState", (), {})()
            request.state.integration = integration_ns
        provider_ns = getattr(integration_ns, PROVIDER, None)
        if provider_ns is None:
            provider_ns = type("IntegrationState", (), {})()
            setattr(integration_ns, PROVIDER, provider_ns)
        provider_ns.token = access_token

        # Legacy flat aliases (kept for one release as a rollback path; safe to remove later)
        request.state.integration_token = access_token
        request.state.integration_provider = PROVIDER

        return {
            "integration_token": access_token,
            "integration_provider": PROVIDER,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware Group Dependency Functions


async def default_dependency(request: Request) -> Dict[str, Any]:
    """
    Dependency function for middleware group: default
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute cors_middleware
    middleware_result = await cors_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result


async def notion_integration_platform_notion_integration_group_dependency(
    request: Request,
) -> Dict[str, Any]:
    """
    Dependency function for middleware group: notion_integration_platform_notion_integration_group
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute notion_integration_middleware
    middleware_result = await notion_integration_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result


async def razorpay_integration_razorpay_integration_group_dependency(
    request: Request,
) -> Dict[str, Any]:
    """
    Dependency function for middleware group: razorpay_integration_razorpay_integration_group
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute razorpay_integration_middleware
    middleware_result = await razorpay_integration_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result
