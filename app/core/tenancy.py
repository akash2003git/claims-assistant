from typing import Annotated

from fastapi import Depends, Header, HTTPException


def get_tenant_id(x_tenant_id: Annotated[str | None, Header()] = None) -> str:
    if not x_tenant_id or not x_tenant_id.strip():
        raise HTTPException(status_code=400, detail="X-Tenant-ID header is required")
    return x_tenant_id.strip()


TenantId = Annotated[str, Depends(get_tenant_id)]
