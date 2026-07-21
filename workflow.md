# Workflow — B2B Lead Gen & CRM Automation

```mermaid
graph LR
    A[Trigger: raw lead export uploaded] --> B[Input: company/domain/industry/size CSV]
    B --> C1[Process: Clay/Apollo-style enrichment -- decision-maker contact]
    B --> C2[Process: ICP scoring -- industry, size, title seniority]
    C1 --> D[Process: segment into Hot/Warm/Cold]
    C2 --> D
    D --> E[Output: n8n webhook -> GoHighLevel routing workflow]
    E --> F1[Hot: call task + Slack alert]
    E --> F2[Warm: 5-touch nurture sequence]
    E --> F3[Cold: quarterly newsletter list]
    F1 --> G[Verify: enriched CSV + tagged GHL contacts]
    F2 --> G
    F3 --> G
```

## What the demo does

1. Takes a raw Apollo/Clay-style lead export (company, domain, industry, employee count)
2. Enriches each lead with a decision-maker name, title, and email
3. Scores every lead against an ICP definition (target industries, company size band, title seniority)
4. Segments Hot (80+) / Warm (50-79) / Cold (<50)
5. Ships the exact n8n workflow that would route each segment into GoHighLevel with the matching
   follow-up cadence: Hot leads get a same-day call task and Slack alert, Warm leads get a nurture
   sequence, Cold leads go to a low-frequency list

## Production version

Swap the CSV upload for a live Clay/Apollo API pull, connect the n8n workflow to the client's real
GoHighLevel sub-account, and schedule the enrichment run daily so new leads get scored and routed
automatically instead of sitting in a spreadsheet.
