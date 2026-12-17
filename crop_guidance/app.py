"""Standalone crop guidance service: python -m uvicorn app:app --port 8100"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from crop_guidance import RULES_VERSION
from crop_guidance.api import install_error_handlers, router

app = FastAPI(title="AquaViz crop guidance")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)
install_error_handlers(app)


@app.get("/health")
def health():
    return {"status": "ok", "rules_version": RULES_VERSION}
