# B2B Lead Gen & CRM Automation — Working Demo

## What This Does
Upload a raw Apollo/Clay-style lead export — the app enriches each company with a decision-maker
contact, scores every lead against an ICP definition, segments Hot/Warm/Cold, and ships the exact
n8n workflow that routes each segment into GoHighLevel with the right follow-up cadence.

## How It Works
Upload raw leads CSV → mock Clay/Apollo enrichment (decision-maker name/title/email) + ICP scoring
(industry, size, seniority) → segment into Hot/Warm/Cold → n8n workflow routes into GoHighLevel with
segment-specific automation (call task, nurture sequence, or newsletter list).

## Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```
"Use sample data" is checked by default and runs against the included 12-lead sample export.

## Configuration
- `ANTHROPIC_API_KEY` (optional) — live Claude-written executive summary. Without it, a realistic
  mock summary is shown.

## Demo Limitations
- Enrichment here is simulated (mock decision-maker names/titles) since it runs against sample data
  with no live Clay/Apollo credentials — production version pulls real contacts via their APIs.
- ICP scoring weights (industry 40%, size 40%, title 20%) are illustrative — the real engagement
  would tune these to the client's actual ideal customer profile.
- The n8n workflow JSON is a working template ready to import, not yet wired to a live GHL sub-account.
