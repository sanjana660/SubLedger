from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routers.customers import router as customers_router
from app.api.routers.health import router as health_router
from app.api.routers.invoices import router as invoices_router
from app.api.routers.payments import router as payments_router
from app.api.routers.plans import router as plans_router
from app.api.routers.subscriptions import router as subscriptions_router
from app.core.config import get_settings
from app.core.database import create_session_factory, create_sqlalchemy_engine
from app.core.errors import AppError
from app.db.base import Base
import app.models  # noqa: F401


def create_app(database_url: str | None = None) -> FastAPI:
    settings = get_settings()
    effective_database_url = database_url or settings.database_url
    app = FastAPI(title=settings.app_name)
    engine = create_sqlalchemy_engine(effective_database_url)
    app.state.session_factory = create_session_factory(effective_database_url)

    Base.metadata.create_all(bind=engine)

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    app.include_router(health_router)
    app.include_router(plans_router)
    app.include_router(customers_router)
    app.include_router(subscriptions_router)
    app.include_router(invoices_router)
    app.include_router(payments_router)
    return app


app = create_app()
