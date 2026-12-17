"""HTTP routes for crop guidance. Mount with app.include_router(router)."""

from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from . import rules
from .engine import InputError, recommend_crops

router = APIRouter(tags=["crop guidance"])


class CropAdviceRequest(BaseModel):
    # Any: the engine validates, so pydantic must not coerce or reject first.
    gwl: Any = None
    month: Any = None


def _advice(gwl, month):
    try:
        return recommend_crops(gwl, month)
    except InputError as error:
        return JSONResponse(status_code=422, content={"status": "INVALID_INPUT", "errors": error.errors})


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
