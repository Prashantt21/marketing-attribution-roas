"""Last-click attribution of Shopify orders to Meta Ads campaigns, and the KPIs built on it."""
import pandas as pd

from .utm import channel, norm_campaign, parse_utm


def attribute(orders, spend):
    o = orders.copy()
    o["date"] = pd.to_datetime(o["created_at"]).dt.date.astype(str)
    utm = o["landing_site"].map(parse_utm)
    o["channel"] = utm.map(channel)
    o["utm_id"] = utm.map(lambda u: u.get("utm_id"))
    o["campaign_key"] = utm.map(lambda u: norm_campaign(u.get("utm_campaign")))

    camps = spend[["campaign_id", "campaign_name"]].drop_duplicates().astype(str)
    camps["campaign_key"] = camps["campaign_name"].map(norm_campaign)
    by_id = dict(zip(camps["campaign_id"], camps["campaign_name"]))
    by_key = dict(zip(camps["campaign_key"], camps["campaign_name"]))
    # Prefer the campaign ID when it was tagged; fall back to the normalised name.
    o["campaign_name"] = [by_id.get(i) if isinstance(i, str) and i in by_id else by_key.get(k)
                          for i, k in zip(o["utm_id"], o["campaign_key"])]
    o.loc[o["channel"] != "Meta Ads", "campaign_name"] = None
    return o


def campaign_kpis(attributed, spend):
    s = spend.groupby("campaign_name", as_index=False)[["spend", "impressions", "clicks"]].sum()
    r = (attributed.dropna(subset=["campaign_name"]).groupby("campaign_name")
         .agg(orders=("order_name", "count"), revenue=("total_price", "sum")).reset_index())
    k = s.merge(r, on="campaign_name", how="left").fillna({"orders": 0, "revenue": 0})
    k["roas"] = k["revenue"] / k["spend"]
    k["cpa"] = k["spend"] / k["orders"].where(k["orders"] > 0)
    k["ctr_pct"] = 100 * k["clicks"] / k["impressions"]
    k["cvr_pct"] = 100 * k["orders"] / k["clicks"]
    return k.sort_values("roas", ascending=False).reset_index(drop=True)


def daily_kpis(attributed, spend):
    d = attributed.groupby("date").agg(total_sales=("total_price", "sum")).reset_index()
    meta = attributed[attributed["channel"] == "Meta Ads"].groupby("date")["total_price"].sum().rename("meta_revenue")
    sp = spend.groupby("date")["spend"].sum().rename("ad_spend")
    d = d.merge(meta, on="date", how="left").merge(sp, on="date", how="left").fillna(0)
    d["roas"] = d["meta_revenue"] / d["ad_spend"]
    d["ad_spend_pct_of_sales"] = 100 * d["ad_spend"] / d["total_sales"]
    return d


def budget_moves(kpis, floor_roas=2.0):
    """Suggest moving 25% of budget from campaigns under the ROAS floor to the best performer.

    naive_extra_revenue assumes ROAS holds as spend changes. It will not fully: retargeting
    audiences saturate, so treat this as a starting point for a test, not a forecast.
    """
    best = kpis.iloc[0]
    moves = []
    for _, r in kpis[kpis["roas"] < floor_roas].iterrows():
        amt = 0.25 * r["spend"]
        moves.append({"from": r["campaign_name"], "to": best["campaign_name"], "amount": round(amt),
                      "naive_extra_revenue": round(amt * (best["roas"] - r["roas"]))})
    return pd.DataFrame(moves)
