from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime, timedelta, timezone
from starlette.responses import RedirectResponse, JSONResponse
from app.core.database import SessionLocal
from app.models.url import URLMap, Click
from app.schemas.url import CreateShortURLRequest, CreateShortURLResponse, StatsResponse, ClickDetail
from app.core.utils import generate_shortcode
from app.core.security import api_key_auth
from app.core.config import get_settings

router = APIRouter()
settings = get_settings()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/shorturls", response_model=CreateShortURLResponse, status_code=status.HTTP_201_CREATED)
def create_short_url(payload: CreateShortURLRequest, db: Session = Depends(get_db), auth: bool = Depends(api_key_auth)):
    # Determine shortcode
    code = payload.shortcode or generate_shortcode()
    # Ensure uniqueness
    exists = db.scalar(select(URLMap).where(URLMap.shortcode == code))
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Shortcode already exists")
    # Compute expiry
    mins = payload.validity or 30
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(minutes=mins)
    # Persist
    record = URLMap(original_url=str(payload.url), shortcode=code, expiry=expiry)
    db.add(record)
    db.commit()
    db.refresh(record)
    # Response
    return CreateShortURLResponse(shortLink=f"{settings.HOSTNAME}/{code}", expiry=record.expiry)

@router.get("/{shortcode}")
def redirect(shortcode: str, request: Request, db: Session = Depends(get_db)):
    rec = db.scalar(select(URLMap).where(URLMap.shortcode == shortcode))
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shortcode not found")
    now = datetime.now(timezone.utc)
    if rec.expiry <= now:
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="Short URL expired")
    # Record click
    referrer = request.headers.get("referer")
    geo = request.headers.get("x-geo-country")
    client_ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    click = Click(url_id=rec.id, referrer=referrer, geo=geo, client_ip=client_ip, user_agent=ua)
    db.add(click)
    db.commit()
    # Redirect
    return RedirectResponse(url=rec.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)

@router.get("/shorturls/{shortcode}/stats", response_model=StatsResponse)
def stats(shortcode: str, db: Session = Depends(get_db), auth: bool = Depends(api_key_auth)):
    rec = db.scalar(select(URLMap).where(URLMap.shortcode == shortcode))
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shortcode not found")
    clicks = db.scalars(select(Click).where(Click.url_id == rec.id).order_by(Click.timestamp.desc())).all()
    details = [ClickDetail(timestamp=c.timestamp, referrer=c.referrer, geo=c.geo) for c in clicks]
    return StatsResponse(
        totalClicks=len(clicks),
        originalUrl=rec.original_url,
        createdAt=rec.created_at,
        expiry=rec.expiry,
        clickDetails=details
    )
