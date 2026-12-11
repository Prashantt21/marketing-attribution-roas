"""Run attribution end to end and write CSV reports and charts to reports/."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from attribution.model import attribute, budget_moves, campaign_kpis, daily_kpis

ROSE, PLUM, GREY = "#e0567a", "#3b2a44", "#b9aec2"


def main(data="data", out="reports"):
    out = Path(out)
    out.mkdir(exist_ok=True)
    spend = pd.read_csv(Path(data) / "meta_ads_daily.csv", dtype={"campaign_id": str})
    orders = pd.read_csv(Path(data) / "shopify_orders.csv")
    att = attribute(orders, spend)
    k = campaign_kpis(att, spend)
    d = daily_kpis(att, spend)
    moves = budget_moves(k)
    k.round(2).to_csv(out / "campaign_kpis.csv", index=False)
    d.round(2).to_csv(out / "daily_kpis.csv", index=False)
    moves.to_csv(out / "budget_moves.csv", index=False)

    meta_orders = (att["channel"] == "Meta Ads").sum()
    matched = att["campaign_name"].notna().sum()
    print(f"Orders: {len(att)}, from Meta Ads: {meta_orders}, matched to a campaign: {matched} "
          f"({100 * matched / meta_orders:.1f}%)")
    print(f"Blended ROAS: {k['revenue'].sum() / k['spend'].sum():.2f}  "
          f"Ad spend % of sales: {100 * k['spend'].sum() / att['total_price'].sum():.1f}%\n")
    print(k[["campaign_name", "spend", "orders", "revenue", "roas", "cpa"]].round(2).to_string(index=False))
    print("\nSuggested budget moves:\n" + (moves.to_string(index=False) if len(moves) else "none"))

    fig, ax = plt.subplots(figsize=(8, 3.6))
    kk = k.sort_values("roas")
    colors = [ROSE if r >= 2 else GREY for r in kk["roas"]]
    ax.barh(kk["campaign_name"].str.replace("_", " "), kk["roas"], color=colors)
    ax.axvline(2, color=PLUM, lw=1, ls="--")
    ax.text(2.05, -0.45, "ROAS target 2.0", color=PLUM, fontsize=9)
    for y, v in enumerate(kk["roas"]):
        ax.text(v + 0.05, y, f"{v:.2f}", va="center", fontsize=9)
    ax.set_title("Return on ad spend by campaign (last-click)", loc="left", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "roas_by_campaign.png", dpi=150)

    fig, ax = plt.subplots(figsize=(8, 3.6))
    dd = d.copy()
    dd["date"] = pd.to_datetime(dd["date"])
    w = dd.set_index("date")[["ad_spend", "meta_revenue"]].resample("W").sum()
    ax.plot(w.index, w["meta_revenue"] / 1000, color=ROSE, lw=2.5, label="Meta-attributed revenue")
    ax.plot(w.index, w["ad_spend"] / 1000, color=PLUM, lw=2, label="Ad spend")
    ax.set_ylabel("Rs thousand per week")
    ax.set_title("Weekly ad spend vs attributed revenue", loc="left", fontsize=12)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "spend_vs_revenue.png", dpi=150)


if __name__ == "__main__":
    main()
