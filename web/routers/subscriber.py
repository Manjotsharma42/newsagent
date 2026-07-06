"""
Subscriber routes for self-service subscription management.
"""

import sys
import os
import secrets
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Depends, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.database import get_db, Subscriber
from web.app import templates
from config import NEWS_CATEGORIES, NEWS_PROVIDERS, DEFAULT_NEWS_PROVIDER, DEFAULT_NEWS_CATEGORY

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/subscribe", response_class=HTMLResponse)
async def subscribe_form(request: Request):
    return templates.TemplateResponse("subscribe.html", {
        "request": request,
        "categories": NEWS_CATEGORIES,
        "providers": NEWS_PROVIDERS,
    })


@router.post("/subscribe")
async def subscribe(
    request: Request,
    email: str = Form(...),
    name: str = Form(""),
    language: str = Form("en"),
    category: str = Form(DEFAULT_NEWS_CATEGORY),
    source: str = Form(DEFAULT_NEWS_PROVIDER),
    delivery_method: str = Form("email"),
    db: Session = Depends(get_db),
):
    existing = db.query(Subscriber).filter(Subscriber.email == email).first()
    if existing:
        if not existing.is_active:
            existing.is_active = True
            existing.updated_at = datetime.utcnow()
            db.commit()
        return templates.TemplateResponse("subscribe.html", {
            "request": request,
            "message": "You are already subscribed. Your preferences have been updated.",
            "message_type": "info",
            "categories": NEWS_CATEGORIES,
            "providers": NEWS_PROVIDERS,
        })

    token = secrets.token_hex(32)
    sub = Subscriber(
        email=email,
        name=name,
        language=language,
        category=category,
        source=source,
        delivery_method=delivery_method,
        is_active=True,
        verified=True,
        unsubscribe_token=token,
    )
    db.add(sub)
    db.commit()

    return templates.TemplateResponse("subscribe.html", {
        "request": request,
        "message": "Subscription successful! You will now receive news digests.",
        "message_type": "success",
        "categories": NEWS_CATEGORIES,
        "providers": NEWS_PROVIDERS,
    })


@router.get("/unsubscribe", response_class=HTMLResponse)
async def unsubscribe_form(request: Request, token: str = Query(None), db: Session = Depends(get_db)):
    if token:
        sub = db.query(Subscriber).filter(Subscriber.unsubscribe_token == token).first()
        if sub:
            sub.is_active = False
            sub.updated_at = datetime.utcnow()
            db.commit()
            return templates.TemplateResponse("unsubscribe.html", {
                "request": request,
                "message": "You have been unsubscribed successfully.",
                "message_type": "success",
            })

    return templates.TemplateResponse("unsubscribe.html", {
        "request": request,
        "token": token,
    })


@router.post("/unsubscribe")
async def unsubscribe(email: str = Form(...), db: Session = Depends(get_db)):
    sub = db.query(Subscriber).filter(Subscriber.email == email).first()
    if sub:
        sub.is_active = False
        sub.updated_at = datetime.utcnow()
        db.commit()
        return JSONResponse({"status": "ok", "message": "Unsubscribed successfully"})
    return JSONResponse({"status": "error", "message": "Email not found"}, status_code=404)


@router.get("/preferences", response_class=HTMLResponse)
async def preferences_form(request: Request, token: str = Query(...), db: Session = Depends(get_db)):
    sub = db.query(Subscriber).filter(Subscriber.unsubscribe_token == token).first()
    if not sub:
        return templates.TemplateResponse("unsubscribe.html", {
            "request": request,
            "message": "Invalid token.",
            "message_type": "error",
        })

    return templates.TemplateResponse("preferences.html", {
        "request": request,
        "subscriber": sub,
        "categories": NEWS_CATEGORIES,
        "providers": NEWS_PROVIDERS,
    })


@router.post("/preferences")
async def update_preferences(
    token: str = Form(...),
    name: str = Form(""),
    language: str = Form("en"),
    category: str = Form(DEFAULT_NEWS_CATEGORY),
    source: str = Form(DEFAULT_NEWS_PROVIDER),
    delivery_method: str = Form("email"),
    db: Session = Depends(get_db),
):
    sub = db.query(Subscriber).filter(Subscriber.unsubscribe_token == token).first()
    if not sub:
        return JSONResponse({"status": "error", "message": "Invalid token"}, status_code=404)

    sub.name = name
    sub.language = language
    sub.category = category
    sub.source = source
    sub.delivery_method = delivery_method
    sub.updated_at = datetime.utcnow()
    db.commit()

    return JSONResponse({"status": "ok", "message": "Preferences updated"})
