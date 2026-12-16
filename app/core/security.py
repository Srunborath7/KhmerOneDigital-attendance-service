from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.core.config import settings
from app.core.enum import AccountRole, TokenType

bearer_scheme = HTTPBearer()


class TokenPayload(BaseModel):
    """Decoded JWT claims issued by auth-service."""

    sub: UUID
    role: AccountRole
    company_code: str | None = None
    permissions: list[str] = []
    type: TokenType
    exp: int
    iat: int


def decode_access_token(token: str) -> TokenPayload:
    """Decode and validate an access JWT issued by auth-service."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        raw_payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        payload = TokenPayload(**raw_payload)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except (jwt.PyJWTError, ValueError):
        raise credentials_exception

    if payload.type != TokenType.ACCESS:
        raise credentials_exception
    return payload


def get_current_token(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> TokenPayload:
    """FastAPI dependency returning the validated JWT payload."""
    return decode_access_token(credentials.credentials)


def require_roles(*allowed_roles: AccountRole):
    """Dependency factory restricting access to specific AccountRole values."""

    def _role_guard(token: TokenPayload = Depends(get_current_token)) -> TokenPayload:
        if token.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions.",
            )
        return token

    return _role_guard


def require_permission(permission: str):
    """Dependency factory restricting access to tokens carrying a specific permission code."""

    def _permission_guard(token: TokenPayload = Depends(get_current_token)) -> TokenPayload:
        if token.role == AccountRole.SUPER_ADMIN:
            return token
        if permission not in token.permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission: {permission}",
            )
        return token

    return _permission_guard
