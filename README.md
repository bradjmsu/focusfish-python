# FocusFish Python SDK

Official zero-dependency Python client for [FocusFish](https://focusfish.ai): classify, score, and research companies and people with sources.

- **Website:** https://focusfish.ai
- **Documentation:** https://docs.focusfish.ai
- **OpenAPI 3.1 Spec:** https://api.focusfish.ai/api/v1/docs/openapi.json?scope=public
- **Remote MCP Server:** `https://app.focusfish.ai/mcp`

## Installation

```bash
pip install focusfish
```

## Quick Start

Set `FOCUSFISH_API_KEY` in your environment (or pass `api_key=` directly):

```python
from focusfish import FocusFishClient

client = FocusFishClient()

# Check API key connection
me = client.whoami()

# Get a company profile with NAICS and ownership
profile = client.company_profile(domain="example.com")

# Classify an account into your custom buckets
bucket = client.evaluate_classify(
    domain="example.com",
    buckets=["B2B SaaS", "Agency", "Ecommerce", "Other"],
    question="What primary business model fits this company?",
)

# Score a lead on your own rubric
score = client.evaluate_score(
    domain="example.com",
    question="How strong is this company's outbound sales motion?",
    levels=["Low", "Medium", "High"],
)

# Ask a grounded yes/no qualification question
check = client.evaluate_check(
    domain="example.com",
    question="Does this company publish a public API?",
)
```

## Supported Endpoints

Covers all 29 public REST endpoints:
- **Account & Jobs:** `whoami`, `get_job`
- **Evaluate:** `evaluate_classify`, `evaluate_score`, `evaluate_check`, `evaluate_extract`, `evaluate_deep_check`, `evaluate_deep_extract`, `evaluate_company`, `evaluate_person`
- **Company:** `company_profile`, `company_resolve`, `company_stack`, `company_hiring`, `company_news`, `company_footprint`
- **Person:** `person_profile`, `person_movement`, `person_mentions`, `person_playbook`
- **Briefs:** `brief_company`, `brief_company_summary`, `brief_person`, `brief_person_summary`
- **Contact Verification:** `email_find`, `email_from_linkedin`, `email_unmask`, `email_verify`, `phone_find`

## License

MIT
