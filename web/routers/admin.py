"""
Admin routes for the News AI Agent dashboard.
"""

import sys
import os
import json
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Depends, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.database import get_db, Subscriber, Article, DeliveryLog, ScheduleConfig
from web.app import templates, scheduler
from config import ADMIN_USERNAME, ADMIN_PASSWORD, SCHEDULE_TIME, NEWS_CATEGORIES, NEWS_PROVIDERS, DEFAULT_NEWS_PROVIDER, DEFAULT_NEWS_CATEGORY

logger = logging.getLogger(__name__)

router = APIRouter()


def verify_admin(username: str, password: str) -> bool:
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    total_subs = db.query(func.count(Subscriber.id)).scalar() or 0
    active_subs = db.query(func.count(Subscriber.id)).filter(Subscriber.is_active.is_(True)).scalar() or 0
    total_articles = db.query(func.count(Article.id)).scalar() or 0
    today = datetime.utcnow().date()
    today_deliveries = db.query(func.count(DeliveryLog.id)).filter(
        func.date(DeliveryLog.delivered_at) == today
    ).scalar() or 0

    recent_articles = db.query(Article).order_by(Article.processed_at.desc()).limit(10).all()
    recent_subs = db.query(Subscriber).order_by(Subscriber.subscribed_at.desc()).limit(5).all()
    schedules = db.query(ScheduleConfig).all()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_subs": total_subs,
        "active_subs": active_subs,
        "total_articles": total_articles,
        "today_deliveries": today_deliveries,
        "recent_articles": recent_articles,
        "recent_subs": recent_subs,
        "schedules": schedules,
    })


@router.get("/subscribers", response_class=HTMLResponse)
async def subscriber_list(request: Request, db: Session = Depends(get_db)):
    subs = db.query(Subscriber).order_by(Subscriber.subscribed_at.desc()).all()
    return templates.TemplateResponse("subscribers.html", {
        "request": request,
        "subscribers": subs,
    })


@router.post("/subscribers/{sub_id}/toggle")
async def toggle_subscriber(sub_id: int, db: Session = Depends(get_db)):
    sub = db.query(Subscriber).filter(Subscriber.id == sub_id).first()
    if not sub:
        return JSONResponse({"error": "Not found"}, status_code=404)
    sub.is_active = not sub.is_active
    db.commit()
    return JSONResponse({"is_active": sub.is_active})


@router.post("/subscribers/{sub_id}/delete")
async def delete_subscriber(sub_id: int, db: Session = Depends(get_db)):
    sub = db.query(Subscriber).filter(Subscriber.id == sub_id).first()
    if not sub:
        return JSONResponse({"error": "Not found"}, status_code=404)
    db.delete(sub)
    db.commit()
    return JSONResponse({"ok": True})


@router.get("/schedules", response_class=HTMLResponse)
async def schedule_list(request: Request, db: Session = Depends(get_db)):
    schedules = db.query(ScheduleConfig).all()
    return templates.TemplateResponse("schedules.html", {
        "request": request,
        "schedules": schedules,
        "categories": NEWS_CATEGORIES,
        "providers": NEWS_PROVIDERS,
    })


@router.post("/schedules/create")
async def create_schedule(
    name: str = Form(...),
    cron_expression: str = Form(...),
    category: str = Form(DEFAULT_NEWS_CATEGORY),
    provider: str = Form(DEFAULT_NEWS_PROVIDER),
    delivery_method: str = Form("email"),
    query: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    cfg = ScheduleConfig(
        job_id=f"news_{datetime.utcnow().timestamp()}",
        name=name,
        cron_expression=cron_expression,
        category=category,
        provider=provider,
        delivery_method=delivery_method,
        query=query,
    )
    db.add(cfg)
    db.commit()
    return RedirectResponse(url="/admin/schedules", status_code=303)


@router.post("/schedules/{sched_id}/toggle")
async def toggle_schedule(sched_id: int, db: Session = Depends(get_db)):
    cfg = db.query(ScheduleConfig).filter(ScheduleConfig.id == sched_id).first()
    if not cfg:
        return JSONResponse({"error": "Not found"}, status_code=404)
    cfg.enabled = not cfg.enabled
    db.commit()
    return JSONResponse({"enabled": cfg.enabled})


@router.post("/schedules/{sched_id}/delete")
async def delete_schedule(sched_id: int, db: Session = Depends(get_db)):
    cfg = db.query(ScheduleConfig).filter(ScheduleConfig.id == sched_id).first()
    if not cfg:
        return JSONResponse({"error": "Not found"}, status_code=404)
    db.delete(cfg)
    db.commit()
    return JSONResponse({"ok": True})


@router.get("/articles", response_class=HTMLResponse)
async def article_list(
    request: Request,
    page: int = Query(1, ge=1),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    per_page = 20
    q = db.query(Article)
    if category:
        q = q.filter(Article.category == category)
    total = q.count()
    articles = q.order_by(Article.processed_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    total_pages = max(1, (total + per_page - 1) // per_page)

    return templates.TemplateResponse("articles.html", {
        "request": request,
        "articles": articles,
        "page": page,
        "total_pages": total_pages,
        "category": category,
        "categories": NEWS_CATEGORIES,
    })


@router.post("/trigger")
async def trigger_news(
    category: str = Form(DEFAULT_NEWS_CATEGORY),
    provider: str = Form(DEFAULT_NEWS_PROVIDER),
    db: Session = Depends(get_db),
):
    try:
        from news_ai_agent import MultiLanguageNewsAgent

        agent = MultiLanguageNewsAgent(provider=provider)
        count, articles = agent.run(
            category=category,
            delivery_dest="email",
            provider=provider,
        )

        for a in articles:
            existing = db.query(Article).filter(Article.url == a.get("url")).first()
            if not existing:
                db.add(Article(
                    title=a.get("title_en", ""),
                    source=a.get("source", {}).get("name", ""),
                    summary_en=a.get("summary_en", ""),
                    content_full=a.get("content_full", ""),
                    url=a.get("url", ""),
                    url_to_image=a.get("image", ""),
                    published_at=datetime.fromisoformat(a.get("publishedAt", "").replace("Z", "+00:00")) if a.get("publishedAt") else None,
                    category=category,
                    provider=provider,
                    translations=json.dumps(a.get("translations", {}), ensure_ascii=False),
                ))

        db.commit()
        return JSONResponse({"status": "ok", "articles_processed": count})
    except Exception as e:
        logger.error(f"Trigger failed: {e}")
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)
