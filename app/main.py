from __future__ import annotations

from typing import Literal

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field, StringConstraints
from typing_extensions import Annotated

from . import engine
from .common import DISCLAIMER, VENDOR, require_auth

app = FastAPI(title="US Healthcare HIPAA FTC Guard", version="1.0.0",
              description=f"Pre-publication guardrail for US providers' review replies and promotions, by {VENDOR}." + "\n\n" + DISCLAIMER)


class CheckRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000, examples=["Thanks! We hope your Botox results look great."])
    context: Literal["review_reply", "marketing", "review_solicitation"] = "review_reply"
    sensitive_terms: list[Annotated[str, StringConstraints(max_length=100)]] = Field(
        default_factory=list, max_length=50)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": app.version}


@app.post("/v1/check", dependencies=[Depends(require_auth)])
def check(request: CheckRequest) -> dict:
    """Stateless: the submitted text is neither stored nor logged by this service."""
    return engine.check(request.text, request.context, request.sensitive_terms)
