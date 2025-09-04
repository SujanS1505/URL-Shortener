from fastapi import Header, HTTPException, status, Depends
from app.core.config import get_settings

settings = get_settings()

async def api_key_auth(x_api_key: str | None = Header(default=None)):
    if x_api_key != settings.API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
    return True
