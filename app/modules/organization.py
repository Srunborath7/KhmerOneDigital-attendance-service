from fastapi import Depends, Header, HTTPException, status

from app.core.enum import AccountRole
from app.core.security import TokenPayload, get_current_token


def get_company_code(
    token: TokenPayload = Depends(get_current_token),
    company_code: str | None = Header(default=None, alias="company_code"),
) -> str | None:
    """Return company_code from tenant-code header (for super_admin) or JWT claims."""
    if token.role == AccountRole.SUPER_ADMIN and company_code:
        return company_code
    return token.company_code


def require_company_code(
    company_code: str | None = Depends(get_company_code),
) -> str:
    """Ensure the authenticated request resolves a company_code."""
    if not company_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token does not contain a company_code.",
        )
    return company_code
