# US Healthcare HIPAA FTC Guard

*by ClearLabel Labs / InventorINTP*

[![RapidAPI — free tier 100 requests/month](https://img.shields.io/badge/RapidAPI-Try%20free%20%C2%B7%20100%20req%2Fmo-0072FF?logo=rapid&logoColor=white)](https://rapidapi.com/inventorintp/api/us-healthcare-hipaa-ftc-guard)

**▶ Try it on RapidAPI — free tier 100 requests/month, hosted and key-managed by RapidAPI:** <https://rapidapi.com/inventorintp/api/us-healthcare-hipaa-ftc-guard>

### 30-second quickstart (RapidAPI — no deploy)

Subscribe to the free BASIC plan on [RapidAPI](https://rapidapi.com/inventorintp/api/us-healthcare-hipaa-ftc-guard), copy your `x-rapidapi-key`, then run:

```bash
curl -s -X POST "https://us-healthcare-hipaa-ftc-guard.p.rapidapi.com/v1/check" \
  -H "content-type: application/json" \
  -H "x-rapidapi-host: us-healthcare-hipaa-ftc-guard.p.rapidapi.com" \
  -H "x-rapidapi-key: YOUR_RAPIDAPI_KEY" \
  -d '{"text":"Sorry your Botox did not last. We reviewed your appointment and your insurance balance.","context":"review_reply"}'
```

```python
import requests

response = requests.post(
    "https://us-healthcare-hipaa-ftc-guard.p.rapidapi.com/v1/check",
    headers={
        "content-type": "application/json",
        "x-rapidapi-host": "us-healthcare-hipaa-ftc-guard.p.rapidapi.com",
        "x-rapidapi-key": "YOUR_RAPIDAPI_KEY",
    },
    json={
        "text": "Sorry your Botox did not last. We reviewed your appointment and your insurance balance.",
        "context": "review_reply",
    },
    timeout=60,
)
print(response.json()["verdict"])
# → "block"
```

**Plans**

| Plan | Price | Requests / month |
|---|---|---|
| BASIC | $0 | 100 |
| PRO | $19 | 2,000 |
| ULTRA | $79 | 15,000 |

Quotas are enforced per month with no overage fee: a request beyond the quota is refused until the next period. The free-tier backend runs on a Render instance that may sleep when idle, so the first call after a quiet period can take ~15–30 s; later calls are fast.


## Check the reply before you post it

A short answer to an angry review can confirm that someone was your patient. HHS has settled over this, for example in [a $23,000 dental practice settlement](https://www.hhs.gov/about/news/2022/12/14/hhs-civil-rights-office-enters-settlement-with-dental-practice-over-disclosures-of-patients-protected-health-information.html) announced in December 2022. Separately, the FTC's [rule on reviews and testimonials](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465), effective October 21, 2024, covers paid sentiment, insider reviews and review suppression.

**Built for** MedSpas, dental and medical practices, pharmacies, reputation-management software and marketing agencies.

- Pre-publish check for review replies, promotions and review requests
- Each finding names the rule and the triggering span
- Stateless API with a safe fallback reply

> **Disclaimer.** This API provides automated screening / reference lookup only and does NOT constitute legal, regulatory, medical, or compliance advice. Absence of a match ('not found' / 'pass') does not guarantee legal compliance or absence of restrictions. Users are solely responsible for independent verification against official sources and qualified legal counsel.


## Run locally (self-host)

```bash
pip install -r requirements-dev.txt
pytest
uvicorn app.main:app --port 8000      # docs at /docs
```

| Item | Value |
|---|---|
| Health | `GET /health` |
| Main endpoint | `POST /v1/check` |
| Spec | `openapi.yaml` (OpenAPI 3.0.3; regenerate with `python scripts/gen_openapi.py`) |
| Auth | Set `API_KEY` (header `X-API-Key`) or `RAPIDAPI_PROXY_SECRET`. **If neither is set the API is open.** |
| Config | See `.env.example` (export the variables; the file is not auto-loaded) |


**Deployment:** one Render web service (`uvicorn app.main:app`) and a RapidAPI listing. Deliberately
not published to Apify: Apify persists Actor input, and this endpoint is built to receive text that may
still contain patient details.

## Example

Produced by the engine. Digits in evidence snippets are masked.

Request:

```
POST /v1/check
{
  "text": "Sorry your Botox did not last. We reviewed your appointment and your insurance balance.",
  "context": "review_reply"
}
```

Response:

```json
{
  "verdict": "block",
  "context": "review_reply",
  "findings": [
    {
      "id": "relationship_confirmation",
      "severity": "high",
      "rule": "45 CFR 164.502(a)",
      "why": "Confirms the reviewer was a patient.",
      "evidence": "your appointment",
      "span": [
        43,
        59
      ],
      "reference": "https://www.hhs.gov/about/news/2022/12/14/hhs-civil-rights-office-enters-settlement-with-dental-practice-over-disclosures-of-patients-protected-health-information.html"
    },
    {
      "id": "clinical_detail",
      "severity": "high",
      "rule": "45 CFR 164.502(a)",
      "why": "Links a health service or condition to an identifiable person.",
      "evidence": "your Botox",
      "span": [
        6,
        16
      ],
      "reference": "https://www.hhs.gov/about/news/2022/12/14/hhs-civil-rights-office-enters-settlement-with-dental-practice-over-disclosures-of-patients-protected-health-information.html"
    },
    {
      "id": "billing_detail",
      "severity": "high",
      "rule": "45 CFR 164.502(a)",
      "why": "Discloses billing or insurance information.",
      "evidence": "your insurance",
      "span": [
        64,
        78
      ],
      "reference": "https://www.hhs.gov/about/news/2022/12/14/hhs-civil-rights-office-enters-settlement-with-dental-practice-over-disclosures-of-patients-protected-health-information.html"
    }
  ],
  "coverage": "English pattern rules. Paraphrased or implied disclosures can pass; human review required.",
  "applicability": "HIPAA binds covered entities and business associates; state privacy laws may also apply.",
  "disclaimer": "This API provides automated screening / reference lookup only and does NOT constitute legal, regulatory, medical, or compliance advice. Absence of a match ('not found' / 'pass') does not guarantee legal compliance or absence of restrictions. Users are solely responsible for independent verification against official sources and qualified legal counsel.",
  "provider": "ClearLabel Labs / InventorINTP",
  "suggested_reply": "Thank you for the feedback. Privacy laws limit what we can discuss here. Please contact our office directly so we can address your concerns."
}
```

## Verification status (2026-12-12)

No external service is called at runtime: the checks are local regular-expression rules, so there is no API key
to obtain and no upstream outage to inherit. What was verified on 2026-12-12:

- **Rule citations read from the official sources.** eCFR structure API: 16 CFR Part 465 is *Rule on the Use of
  Consumer Reviews and Testimonials*, with § 465.2 fake or false reviews, § 465.4 buying positive or negative
  reviews, § 465.5 insider reviews, § 465.7 review suppression, § 465.8 misuse of fake social-media indicators;
  and 45 CFR § 164.502 uses and disclosures, § 164.508 authorizations (marketing), § 164.514 other requirements
  (de-identification). Every rule in `app/engine.py` cites one of these.
- **Live HTTP run of the service** (uvicorn on 127.0.0.1): `/health` 200; `POST /v1/check` without a key 401;
  a review reply mentioning an appointment, Botox, an insurance balance and an SSN returned `block` with four
  findings (relationship confirmation, clinical detail, billing detail, direct identifier — the identifier
  redacted as `[redacted]`, digits elsewhere masked); a marketing text with a gift card, staff reviews and a
  lawsuit threat returned `block` on 465.4 / 465.5 / 465.7 plus the endorsement-guide finding; a benign
  thank-you reply returned `no_rule_triggered`.
- **15 unit tests** cover every rule, the context gating, the masking and the stateless response shape.

The transcript is kept in `verification/live-2026-12-12.md`.

## Known limitations

- **Do not send real patient information to a hosted copy** unless you hold the required agreements (e.g. a BAA) with every processor. The service is stateless and logs no request bodies, but hosting itself is a processor relationship.
- English keyword rules only. `no_rule_triggered` does not mean compliant.
- Evidence snippets mask digits, emails and caller-supplied terms, but other names can remain.

## Disclaimer

This API provides automated screening / reference lookup only and does NOT constitute legal, regulatory, medical, or compliance advice. Absence of a match ('not found' / 'pass') does not guarantee legal compliance or absence of restrictions. Users are solely responsible for independent verification against official sources and qualified legal counsel.

Every response repeats this text in its `disclaimer` field.

---

## More regulatory APIs from ClearLabel Labs

| API | What it screens | RapidAPI |
|---|---|---|
| **Regulatory Data API** | Korea MFDS cosmetics + food recalls / inspection failures / enforcement, openFDA aesthetic devices, SEC EDGAR — REST + MCP | [Try free](https://rapidapi.com/inventorintp/api/regulatory-data-api) |
| **Global Cosmetic Compliance API** | Cosmetic ingredients across US, EU CosIng and Korea MFDS Notice 2026-19 | [Try free](https://rapidapi.com/inventorintp/api/global-cosmetic-compliance-api) |
| **Global Supplement Compliance API** | Supplement ingredients and disease claims (US FDA / EU / Korea) | [Try free](https://rapidapi.com/inventorintp/api/global-supplement-compliance-api) |
| **FDA MedSpa Device Warning API** | 510(k) clearances, MAUDE adverse events, recalls, warning letters | [Try free](https://rapidapi.com/inventorintp/api/fda-medspa-device-warning-api) |
| **US Healthcare HIPAA FTC Guard** | HIPAA PHI and FTC 16 CFR 465 pre-publication check for review replies and promotions | [Try free](https://rapidapi.com/inventorintp/api/us-healthcare-hipaa-ftc-guard) |
| **Global Sanctions KYB Bridge** | OFAC SDN, EU list, GLEIF LEI, Korea NTS/FSC registry | [Try free](https://rapidapi.com/inventorintp/api/global-sanctions-kyb-bridge) |
| **Korea Supplement Verify API** | 46,807 MFDS health-functional-food products | [Try free](https://rapidapi.com/inventorintp/api/korea-supplement-verify-api1) |
| **Korea Business Verify API** | NTS business registration status, single + batch (100) | [Try free](https://rapidapi.com/inventorintp/api/korea-business-verify-api) |

All are free to try (100 requests / month) and live on RapidAPI.
