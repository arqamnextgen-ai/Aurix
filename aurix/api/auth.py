"""Authentication and Zero-Trust RBAC Middleware for AURIX V1 API."""

import logging
from typing import Dict, Any, Optional
from fastapi import Header, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from aurix.api.key_manager import global_api_key_manager

logger = logging.getLogger("aurix.api.auth")

security_bearer = HTTPBearer(auto_error=False)


async def authenticate_api_key(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security_bearer),
    authorization: Optional[str] = Header(None),
) -> Dict[str, Any]:
    """Authenticates the incoming Bearer API key.
    
    Accepts both standard Authorization: Bearer <token> header and OpenAPI bearer scheme.
    Enforces hash validation, revocation check, and sliding-window rate limiting.
    """
    token: Optional[str] = None
    if credentials and credentials.credentials:
        token = credentials.credentials
    elif authorization:
        parts = authorization.strip().split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            token = parts[1]
        elif len(parts) == 1:
            token = parts[0]

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "message": "Missing API key. Please supply your AURIX API key as 'Authorization: Bearer aurix_sk_live_...'",
                    "type": "authentication_error",
                    "code": "missing_api_key",
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Validate against API key manager
    key_record = global_api_key_manager.validate_key(token)
    if not key_record:
        logger.warning("Rejected invalid or revoked API key attempt")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "message": "Incorrect or revoked API key provided. Verify your key in the AURIX Developer Console.",
                    "type": "invalid_request_error",
                    "code": "invalid_api_key",
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check sliding-window rate limit
    key_id = key_record["key_id"]
    rpm = key_record.get("rate_limit_rpm", 60)
    allowed, remaining, reset_secs = global_api_key_manager.check_rate_limit(key_id, limit_rpm=rpm)

    if not allowed:
        logger.warning("Rate limit exceeded for key_id %s (RPM limit %d)", key_id, rpm)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": {
                    "message": f"Rate limit reached ({rpm} requests/min). Please slow down and retry in {reset_secs}s.",
                    "type": "rate_limit_error",
                    "code": "rate_limit_exceeded",
                }
            },
            headers={
                "Retry-After": str(reset_secs),
                "X-RateLimit-Limit": str(rpm),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(reset_secs),
            },
        )

    return {
        "key_id": key_id,
        "user_id": key_record["user_id"],
        "tier": key_record.get("tier", "developer_api"),
        "scopes": key_record.get("scopes", []),
        "rate_limit_rpm": rpm,
        "rate_limit_remaining": remaining,
    }


async def optional_authenticate_api_key(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security_bearer),
    authorization: Optional[str] = Header(None),
) -> Optional[Dict[str, Any]]:
    """Optionally authenticates API key if present, allowing public access when omitted."""
    try:
        return await authenticate_api_key(credentials, authorization)
    except HTTPException:
        return None


async def authenticate_developer_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security_bearer),
    authorization: Optional[str] = Header(None),
) -> Dict[str, Any]:
    """Authenticates a developer using either a session token or bearer credential.
    
    Returns authenticated user context dictionary including user_id, email, and tier.
    """
    from aurix.api.user_manager import global_user_manager

    token: Optional[str] = None
    if credentials and credentials.credentials:
        token = credentials.credentials
    elif authorization:
        parts = authorization.strip().split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            token = parts[1]
        elif len(parts) == 1:
            token = parts[0]

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "message": "Authentication required. Missing API key or session token. Please log in to manage API credentials.",
                    "type": "authentication_error",
                    "code": "unauthorized",
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 1. Check if token is a session token
    user = global_user_manager.validate_session(token)
    if user:
        return {
            "user_id": user["user_id"],
            "email": user["email"],
            "name": user["name"],
            "tier": user.get("tier", "developer_api"),
            "auth_type": "session",
        }

    # 2. Check if token is an active API key
    key_record = global_api_key_manager.validate_key(token)
    if key_record:
        key_id = key_record["key_id"]
        rpm = key_record.get("rate_limit_rpm", 60)
        allowed, remaining, reset_secs = global_api_key_manager.check_rate_limit(key_id, limit_rpm=rpm)
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "error": {
                        "message": f"Rate limit reached ({rpm} requests/min). Please slow down and retry in {reset_secs}s.",
                        "type": "rate_limit_error",
                        "code": "rate_limit_exceeded",
                    }
                },
                headers={
                    "Retry-After": str(reset_secs),
                    "X-RateLimit-Limit": str(rpm),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(reset_secs),
                },
            )
        return {
            "user_id": key_record["user_id"],
            "email": f"{key_record['user_id']}@aurix.ai",
            "name": key_record.get("name", "API Key Holder"),
            "tier": key_record.get("tier", "developer_api"),
            "auth_type": "api_key",
            "key_id": key_id,
            "rate_limit_rpm": rpm,
            "rate_limit_remaining": remaining,
        }

    # If key format, return specific API key error message
    if token.startswith("aurix_sk_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "message": "Incorrect or revoked API key provided. Verify your key in the AURIX Developer Console.",
                    "type": "invalid_request_error",
                    "code": "invalid_api_key",
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    # If neither, reject with 401
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={
            "error": {
                "message": "Invalid or expired session. Please log in again.",
                "type": "authentication_error",
                "code": "invalid_session",
            }
        },
        headers={"WWW-Authenticate": "Bearer"},
    )

