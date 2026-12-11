"""Create synthetic Meta Ads spend and Shopify orders with UTM-tagged landing pages.

Campaigns have different true performance, and UTMs are tagged inconsistently
(mixed case, spaces, URL-encoding, missing tags), as they are in real ad accounts.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

CAMPAIGNS = [  # id, name, daily budget (Rs), true conversion rate, avg order value
    ("120001", "Lipstick_Launch_Prospecting", 6000, 0.030, 690),
    ("120002", "Serum_Retargeting", 3500, 0.065, 820),
    ("120003", "Sunscreen_Summer_Broad", 5000, 0.018, 520),
    ("120004", "Kajal_Value_Pack", 2500, 0.040, 430),
    ("120005", "Brand_Awareness_Video", 4000, 0.006, 610),
]


def messy(name, rng):
    """Tag a campaign name the way different people do."""
    return rng.choice([name, name.lower(), name.replace("_", " "), name.replace("_", "%20"), name.upper()])


def main(days=90, seed=11, out="data"):
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    out = Path(out)
    out.mkdir(exist_ok=True)
    start = date(2026, 3, 1)
    spend_rows, orders = [], []
    oid = 1001
    for i in range(days):
        d = start + timedelta(days=i)
        weekend = d.weekday() >= 5
        for cid, name, budget, cvr, aov in CAMPAIGNS:
            spend = round(budget * np_rng.uniform(0.8, 1.1), 2)
            cpm = np_rng.uniform(110, 170)
            impressions = int(spend / cpm * 1000)
            clicks = int(impressions * np_rng.uniform(0.008, 0.016))
            n_orders = np_rng.binomial(clicks, cvr * (1.2 if weekend else 1.0))
            spend_rows.append((d.isoformat(), cid, name, spend, impressions, clicks))
            for _ in range(n_orders):
                val = round(max(199, np_rng.normal(aov, aov * 0.25)), 2)
                url = f"/products/item?utm_source=facebook&utm_medium=paid_social&utm_campaign={messy(name, rng)}"
                if rng.random() < 0.3:
                    url += f"&utm_id={cid}"
                orders.append((f"#{oid}", f"{d.isoformat()} {rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}", val, url))
                oid += 1
        for _ in range(int(np_rng.poisson(55))):  # organic, Google and untagged orders
            src = rng.choice(["/?utm_source=google&utm_medium=cpc&utm_campaign=Brand_Search",
                              "/", "/collections/all", "/?utm_source=instagram&utm_medium=bio"])
            orders.append((f"#{oid}", f"{d.isoformat()} {rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}",
                           round(max(199, np_rng.normal(600, 150)), 2), src))
            oid += 1
    pd.DataFrame(spend_rows, columns=["date", "campaign_id", "campaign_name", "spend", "impressions", "clicks"]) \
        .to_csv(out / "meta_ads_daily.csv", index=False)
    pd.DataFrame(orders, columns=["order_name", "created_at", "total_price", "landing_site"]) \
        .to_csv(out / "shopify_orders.csv", index=False)
    print(f"Wrote {len(spend_rows)} ad-spend rows and {len(orders)} orders to {out}/")


if __name__ == "__main__":
    main()
