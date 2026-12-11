import pandas as pd

from attribution.model import attribute, campaign_kpis
from attribution.utm import channel, norm_campaign, parse_utm


def test_campaign_names_normalise():
    variants = ["Serum_Retargeting", "serum retargeting", "Serum%20Retargeting", "SERUM_RETARGETING"]
    assert {norm_campaign(v) for v in variants} == {"serum_retargeting"}


def test_channel_rules():
    assert channel(parse_utm("/?utm_source=facebook&utm_medium=paid_social")) == "Meta Ads"
    assert channel(parse_utm("/?utm_source=google&utm_medium=cpc")) == "Google Ads"
    assert channel(parse_utm("/")) == "Direct / organic"


def test_roas_and_cpa():
    spend = pd.DataFrame({"date": ["2026-03-01"], "campaign_id": ["1"], "campaign_name": ["A_B"],
                          "spend": [1000.0], "impressions": [10000], "clicks": [100]})
    orders = pd.DataFrame({"order_name": ["#1", "#2"], "created_at": ["2026-03-01 10:00"] * 2,
                           "total_price": [1500.0, 1500.0],
                           "landing_site": ["/?utm_source=facebook&utm_medium=paid_social&utm_campaign=a b",
                                            "/?utm_source=facebook&utm_medium=paid_social&utm_id=1"]})
    k = campaign_kpis(attribute(orders, spend), spend).iloc[0]
    assert (k["orders"], k["roas"], k["cpa"]) == (2, 3.0, 500.0)
