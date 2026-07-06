"""
FastAPI web application for the News AI Agent.
"""

import os
import sys
import logging
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SCHEDULE_TIME, DATABASE_URL, WEB_SECRET_KEY
from models.database import init_db, get_db
from web.routers import admin, subscriber

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

jobstores = {
    "default": SQLAlchemyJobStore(url=DATABASE_URL)
}
executors = {
    "default": ThreadPoolExecutor(4)
}

scheduler = BackgroundScheduler(jobstores=jobstores, executors=executors, timezone="UTC")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    scheduler.start()
    logger.info("APScheduler started with SQLAlchemy persistence")
    yield
    scheduler.shutdown(wait=False)
    logger.info("APScheduler shut down")


app = FastAPI(
    title="News AI Agent",
    description="Multi-language news agent with web dashboard",
    version="2.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

app.include_router(admin.router, prefix="/admin", tags=["admin"])
app.include_router(subscriber.router, prefix="", tags=["subscriber"])


@app.get("/")
async def root():
    return RedirectResponse(url="/admin/dashboard")


@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
