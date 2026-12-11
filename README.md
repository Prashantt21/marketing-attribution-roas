# Marketing attribution and ROAS analytics

Links every Shopify order to the Meta Ads campaign that drove it using UTM tags, then calculates ROAS, CPA and ad spend as a share of sales, so marketing can see daily which campaigns earn their budget.

This is a portfolio rebuild of an attribution pipeline I built as a Data Analyst in D2C beauty eCommerce (Windsor.ai API to Azure SQL to Power BI). The code is written from scratch and **all data is synthetic**, created by `generate_data.py`.

![ROAS by campaign](reports/roas_by_campaign.png)

## The problem

Ad spend lives in Meta Ads Manager and revenue lives in Shopify. Without joining them, the team could only see total spend against total sales, not which campaign was paying off. UTM tags are the link, but they are typed inconsistently: `Serum_Retargeting`, `serum retargeting`, `Serum%20Retargeting`, sometimes with a campaign ID and sometimes without.

## How it works

```mermaid
flowchart LR
    A[Meta Ads daily spend] --> D[Campaign table]
    B[Shopify orders + landing URL] --> C[Parse UTMs, classify channel]
    C --> E{Match campaign}
    D --> E
    E -->|utm_id first, then normalised name| F[Attributed orders]
    F --> G[Campaign KPIs: ROAS, CPA, CTR, CVR]
    F --> H[Daily KPIs: Ad spend % of sales]
    G --> I[Budget suggestions]
```

1. Parse `utm_source`, `utm_medium`, `utm_campaign` and `utm_id` from each order's landing page.
2. Classify the channel: Meta Ads, Google Ads, other tagged, or direct / organic.
3. Match Meta orders to campaigns by ID where tagged, otherwise by a normalised campaign name.
4. Calculate KPIs per campaign and per day, and flag campaigns under a ROAS target.

## Results on the sample data (90 days, 9,818 orders)

- **100%** of Meta-tagged orders matched to a campaign despite inconsistent tagging.
- Blended ROAS **1.80**; ad spend is **28.9%** of total sales.
- Serum Retargeting returns **Rs 4.73 per Rs 1** spent at a CPA of Rs 173. Brand Awareness Video returns Rs 0.35 at a CPA of Rs 1,730.

| Campaign | Spend (Rs) | Orders | Revenue (Rs) | ROAS | CPA (Rs) |
|---|---:|---:|---:|---:|---:|
| Serum Retargeting | 293,839 | 1,700 | 1,391,107 | 4.73 | 173 |
| Lipstick Launch Prospecting | 520,780 | 1,474 | 1,024,962 | 1.97 | 353 |
| Kajal Value Pack | 216,110 | 786 | 340,120 | 1.57 | 275 |
| Sunscreen Summer Broad | 423,712 | 676 | 355,719 | 0.84 | 627 |
| Brand Awareness Video | 344,213 | 199 | 120,501 | 0.35 | 1,730 |

![Weekly spend vs revenue](reports/spend_vs_revenue.png)

**Caveats.** Last-click attribution undervalues awareness campaigns, whose job is to feed retargeting, so a low ROAS there is not a reason to cut it to zero. The budget suggestions in `reports/budget_moves.csv` assume ROAS holds as spend changes; retargeting audiences saturate, so they are a starting point for a controlled test, not a forecast.

## Run it

```bash
pip install -r requirements.txt
python generate_data.py   # synthetic Meta Ads spend + Shopify orders
python run_report.py      # writes reports/*.csv and charts, prints the KPI table
python -m pytest -q
```

## Files

| Path | What it is |
|---|---|
| `attribution/utm.py` | UTM parsing, campaign-name normalisation, channel rules |
| `attribution/model.py` | Attribution, campaign and daily KPIs, budget suggestions |
| `sql/campaign_kpis.sql` | The same KPI query in T-SQL for Azure SQL |
| `reports/` | Generated KPI tables and charts |

## Tech

Python (pandas, matplotlib), SQL. In production, spend arrives daily via the Windsor.ai API into Azure SQL and the KPIs feed a Power BI model used by founders, marketing and finance.

---
Prashant Rajput · [LinkedIn](https://www.linkedin.com/in/prashantrajput21/) · [GitHub](https://github.com/Prashantt21)
