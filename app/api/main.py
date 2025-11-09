from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import auth, games, listings, orders, wallet, loyalty, votes
from app.core.config import settings
from app.core.errors import BusinessError
from app.core.logging import bind_request_context, configure_logging


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(**settings.fastapi_kwargs)

    @app.middleware("http")
    async def request_context(request: Request, call_next):  # type: ignore[override]
        bind_request_context(path=str(request.url))
        response = await call_next(request)
        return response

    @app.exception_handler(BusinessError)
    async def business_error_handler(_: Request, exc: BusinessError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"error": exc.code.value, "message": exc.message, "details": exc.details})

    app.include_router(auth.router)
    app.include_router(games.router)
    app.include_router(listings.router)
    app.include_router(orders.router)
    app.include_router(wallet.router)
    app.include_router(loyalty.router)
    app.include_router(votes.router)

    return app


app = create_app()
