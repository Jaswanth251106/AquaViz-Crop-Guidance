"""HTTP routes for crop guidance. Mount with app.include_router(router)."""

from inspect import isawaitable
from typing import Any

from fastapi import APIRouter, FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from . import rules
from .engine import InputError, recommend_crops

MAX_BODY_BYTES = 4096


def _invalid(errors):
    return JSONResponse(status_code=422, content={"status": "INVALID_INPUT", "errors": errors})


class _CropRoute(APIRoute):
    """Limit the body size and report unreadable bodies as INVALID_INPUT."""

    def get_route_handler(self):
        handle = super().get_route_handler()

        async def limited(request: Request):
            body = b""
            async for chunk in request.stream():
                body += chunk
                if len(body) > MAX_BODY_BYTES:
                    return _invalid([f"body: larger than {MAX_BODY_BYTES} bytes."])
            request._body = body  # the stream is consumed; hand FastAPI the bytes
            try:
                return await handle(request)
            except HTTPException as error:
                if error.status_code != 400:
                    raise
                return _invalid(["body: could not be read as JSON."])

        return limited


router = APIRouter(tags=["crop guidance"], route_class=_CropRoute)


class CropAdviceRequest(BaseModel):
    # Any: the engine validates, so pydantic must not coerce or reject first.
    gwl: Any = None
    month: Any = None


def install_error_handlers(app: FastAPI):
    """Give request validation errors on these routes the INVALID_INPUT shape.

    Other routes keep the handler the app had when this was called.
    """
    previous = app.exception_handlers.get(RequestValidationError, request_validation_exception_handler)

    async def handler(request: Request, exc: RequestValidationError):
        if getattr(request.scope.get("endpoint"), "__module__", None) == __name__:
            return _invalid([f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()])
        response = previous(request, exc)
        return await response if isawaitable(response) else response

    app.add_exception_handler(RequestValidationError, handler)


def _advice(gwl, month):
    try:
        return recommend_crops(gwl, month)
    except InputError as error:
        return _invalid(error.errors)


@router.post("/crop-advice")
def post_crop_advice(body: CropAdviceRequest):
    return _advice(body.gwl, body.month)


@router.get("/crop-advice")
def get_crop_advice(gwl: str | None = None, month: str | None = None):
    return _advice(gwl, month)


@router.get("/crop-advice/rules")
def get_rules():
    return {
        "rules_version": rules.RULES_VERSION,
        "seasons": rules.SEASON_INFO,
        "season_by_month": rules.SEASON_BY_MONTH,
        "transition_hint": rules.TRANSITION_HINT,
        "depth_bands": rules.DEPTH_BANDS,
        "season_adjustment": rules.SEASON_ADJUSTMENT,
        "allowed_needs": rules.ALLOWED_NEEDS,
        "max_plausible_depth_m": rules.MAX_PLAUSIBLE_DEPTH_M,
        "crops": rules.CROPS,
        "disclaimer": rules.DISCLAIMER,
    }
