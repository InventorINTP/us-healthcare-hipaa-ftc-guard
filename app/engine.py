"""Rule-based pre-publication guardrail: HIPAA disclosure risk and FTC 16 CFR 465."""
from __future__ import annotations

import re

from .common import DISCLAIMER, VENDOR

HIPAA_REF = "https://www.hhs.gov/hipaa/for-professionals/compliance-enforcement/agreements/new-vision/index.html"
FTC_REF = "https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465"
F = re.IGNORECASE

# (id, severity, rule, explanation, regex, contexts or None)
RULES = [
    ("relationship_confirmation", "high", "45 CFR 164.502(a)",
     "Confirms the reviewer was a patient.",
     re.compile(r"\b(your (recent |last |first )?(visit|appointment|treatment|procedure|session|consultation|"
                r"surgery|results?|records?|chart|prescription)|as (our|a) patient|when you (came|visited|were) |"
                r"we (treated|saw|examined|prescribed) you)\b", F), {"review_reply"}),
    ("clinical_detail", "high", "45 CFR 164.502(a)",
     "Links a health service or condition to an identifiable person.",
     re.compile(r"\b(your|his|her)\b[^.!?]{0,40}?\b(botox|filler|laser|acne|rosacea|diagnosis|medication|"
                r"implant|crown|x-?ray|lab|pregnancy|infection|allergy|peel|injection)\w*", F), {"review_reply"}),
    ("billing_detail", "high", "45 CFR 164.502(a)", "Discloses billing or insurance information.",
     re.compile(r"\b(your|his|her) (insurance|copay|co-pay|balance|bill|payment plan|deductible)\b", F), None),
    ("contact_identifier", "high", "45 CFR 164.514(b)(2)", "Contains a direct identifier.",
     re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b|[\w.+-]+@[\w-]+\.[\w.]+|"
                r"\b(mrn|dob|date of birth)\b\s*[:#]?\s*[\w/-]+", F), {"review_reply", "marketing"}),
    ("patient_story", "review", "45 CFR 164.508(a)(3)", "Patient story in marketing needs written authorization.",
     re.compile(r"\b(before and after|our patient|patient of the (week|month)|meet our patient)\b", F),
     {"marketing"}),
    ("incentive_for_sentiment", "high", "16 CFR 465.4", "Incentive conditioned on a positive or negative review.",
     re.compile(r"\b(free|discount|gift ?card|credit|\$\s?\d+|\d+% off|reward|raffle|entry)\b[^.!?]{0,80}?"
                r"\b(5[- ]star|five[- ]star|positive|great|good|glowing)\s+(review|rating)|"
                r"\b(5[- ]star|five[- ]star|positive|great|glowing)\s+(review|rating)[^.!?]{0,80}?"
                r"\b(free|discount|gift ?card|credit|\$\s?\d+|\d+% off|reward|raffle)\b", F), None),
    ("insider_review", "high", "16 CFR 465.5", "Staff or relatives asked to review without clear disclosure.",
     re.compile(r"\b(staff|employees?|team members?|family|friends)\b[^.!?]{0,60}?\b(post|write|leave|submit)\w*"
                r"[^.!?]{0,20}?\breviews?\b", F), None),
    ("fabricated_review", "high", "16 CFR 465.2", "Writing reviews in a customer's voice or from no real experience.",
     re.compile(r"\b(fake reviews?|write (a|some|\d+) reviews? (as|pretending)|pose as (a )?(patient|customer)|"
                r"buy (google |yelp )?reviews)\b", F), None),
    ("review_suppression", "high", "16 CFR 465.7", "Threat or condition used to remove or block a negative review.",
     re.compile(r"\b(remove|delete|take down)\b[^.!?]{0,60}?\breview\b[^.!?]{0,80}?\b(or|otherwise|unless)\b|"
                r"\b(sue|legal action|lawyer|attorney)\b[^.!?]{0,80}?\breview\b|"
                r"\breview\b[^.!?]{0,80}?\b(legal action|sue you|our attorney)\b|"
                r"\bagree not to (post|write)\b[^.!?]{0,30}?\breview", F), None),
    ("fake_social_indicators", "high", "16 CFR 465.8", "Buying followers, views or other influence indicators.",
     re.compile(r"\b(buy|purchase|pay for)\w*\b[^.!?]{0,20}?\b(followers|likes|views|subscribers)\b", F), None),
    ("incentive_disclosure", "review", "16 CFR Part 255 (Endorsement Guides)",
     "Incentivised reviews need clear disclosure even without a sentiment condition.",
     re.compile(r"\b(free|discount|gift ?card|credit|reward|raffle)\b[^.!?]{0,60}?\breview\b|"
                r"\breview\b[^.!?]{0,60}?\b(free|discount|gift ?card|credit|reward|raffle)\b", F),
     {"review_solicitation", "marketing"}),
]
SAFE_REPLY = ("Thank you for the feedback. Privacy laws limit what we can discuss here. "
              "Please contact our office directly so we can address your concerns.")


def mask(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", text)
    return re.sub(r"\d", "#", text)


def check(text: str, context: str = "review_reply", sensitive_terms: list[str] | None = None) -> dict:
    findings = []
    for rule_id, severity, citation, why, pattern, contexts in RULES:
        if contexts and context not in contexts:
            continue
        match = pattern.search(text)
        if match:
            evidence = "[redacted]" if rule_id == "contact_identifier" else mask(match.group(0))
            findings.append({"id": rule_id, "severity": severity, "rule": citation, "why": why,
                             "evidence": evidence, "span": [match.start(), match.end()],
                             "reference": HIPAA_REF if citation.startswith("45") else FTC_REF})
    for term in sensitive_terms or []:
        term = term.strip()
        found = term and re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text, F)
        if found:
            findings.append({"id": "caller_supplied_identifier", "severity": "high", "rule": "45 CFR 164.502(a)",
                             "why": "Text contains a name or identifier you asked to block.",
                             "evidence": "[redacted]", "span": [found.start(), found.end()], "reference": HIPAA_REF})
    high = any(f["severity"] == "high" for f in findings)
    out = {"verdict": "block" if high else "review" if findings else "no_rule_triggered", "context": context,
           "findings": findings,
           "coverage": "English pattern rules. Paraphrased or implied disclosures can pass; human review required.",
           "applicability": "HIPAA binds covered entities and business associates; state privacy laws may also apply.",
           "disclaimer": DISCLAIMER, "provider": VENDOR}
    if context == "review_reply" and findings:
        out["suggested_reply"] = SAFE_REPLY
    return out
