import pytest
from fastapi.testclient import TestClient

from app import engine
from app.main import app

client = TestClient(app)


def ids(text, context="review_reply", terms=None):
    return {f["id"] for f in engine.check(text, context, terms)["findings"]}


def test_health():
    assert client.get("/health").status_code == 200


def test_relationship_confirmation():
    assert "relationship_confirmation" in ids("We reviewed your appointment notes.")


def test_clinical_detail():
    assert "clinical_detail" in ids("Sorry your Botox did not last.")


def test_safe_reply_passes_its_own_rules():
    assert engine.check(engine.SAFE_REPLY)["verdict"] == "no_rule_triggered"


def test_identifier_redacted():
    out = engine.check("Call 212-555-0100 or write jane@example.com")
    assert "555" not in str(out) and "jane@" not in str(out) and out["verdict"] == "block"


def test_sensitive_term_redacted():
    out = engine.check("Sorry Zyxandra, that happens.", sensitive_terms=["Zyxandra"])
    assert out["verdict"] == "block" and "Zyxandra" not in str(out)


@pytest.mark.parametrize("text,rule", [
    ("Get 20% off for a 5-star review!", "incentive_for_sentiment"),
    ("All staff please post a review this week.", "insider_review"),
    ("Can you buy Google reviews for us?", "fabricated_review"),
    ("Remove your review or we will call our attorney.", "review_suppression"),
    ("Let's buy followers for the launch.", "fake_social_indicators"),
])
def test_ftc_rules(text, rule):
    assert rule in ids(text, "review_solicitation")


def test_neutral_incentive_is_review_not_block():
    out = engine.check("Leave a review and enter our raffle.", "review_solicitation")
    assert out["verdict"] == "review"


def test_auth_and_validation(monkeypatch):
    assert client.post("/v1/check", json={"text": ""}).status_code == 422
    monkeypatch.setenv("API_KEY", "k")
    assert client.post("/v1/check", json={"text": "hello"}).status_code == 401
