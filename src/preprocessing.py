import pandas as pd

from .inspect_data import reports


def localize(o):
    utc = o.source_system.eq("legacy_pos")
    assert utc.equals(o.created_at.str.endswith("Z"))
    t = pd.to_datetime(o.created_at, format="mixed", utc=True)
    return t.dt.tz_localize(None) + pd.to_timedelta(utc.astype(int) * 330, unit="m")


def clean(t, write_reports=True):
    o = t["orders"].copy()
    n = len(o)
    checks = []

    def check(issue, method, count, action):
        checks.append(["orders", issue, method, n, count, 100 * count / n, action])

    check("Exact repeats", "All columns", o.duplicated().sum(), "Collapse by normalized ID")
    o["ist"] = localize(o)
    for name, key in [
        ("customers", "customer_id"),
        ("stores", "store_id"),
        ("riders", "rider_id"),
        ("experiment_assignment", "customer_id"),
    ]:
        dim = t[name]
        assert dim[key].is_unique and dim[key].notna().all()
        missing = (~o[key].isin(dim[key])).sum()
        check("Orphans " + name, key, missing, "Reject non-test orphans")
        assert o.loc[~o[key].isin(dim[key]), "is_test"].all()
    canonical = o.store_id.map(t["stores"].set_index("store_id").city)
    check("City variants", "Compare store city", o.city.ne(canonical).sum(), "Use store city")
    o["city"] = canonical
    check("UTC records", "Z suffix", o.source_system.eq("legacy_pos").sum(), "Add 330 minutes")
    check(
        "Duplicate IDs",
        "Excess keys",
        o.order_id.duplicated().sum(),
        "Keep one after normalized comparison",
    )
    o = o.drop(columns=["created_at", "source_system"]).drop_duplicates()
    print("conflicts", o.order_id.duplicated().sum(), flush=True)
    assert o.order_id.is_unique
    check("Test records", "Unique ID flag", o.is_test.sum(), "Exclude")
    o = o[~o.is_test]
    assert set(o.status) == {"CANCELLED", "REFUNDED", "DELIVERED"}
    d = o[o.status == "DELIVERED"].set_index("order_id")
    r = o[o.status == "REFUNDED"]
    assert r.order_id.str.endswith("-R").all()
    linked = d.loc[r.order_id.str.removesuffix("-R")]
    assert (linked.customer_id.values == r.customer_id.values).all()
    assert (r.gmv < 0).all() and (-r.gmv.values <= linked.gmv.values).all()
    assert (r[["delivery_fee", "discount"]] == 0).all().all()
    assert not d.drop(columns="promo_code").isna().any().any()
    assert (d.gmv > 0).all() and (d.discount.between(0, d.gmv)).all()
    check("Refunds", "Suffix and customer", len(r), "Subtract once from original GMV")
    check(
        "Cancellations",
        "Non-test status",
        len(o) - len(r) - len(d),
        "Exclude from delivered economics",
    )
    mismatch = ((d.ist.dt.hour < 4) != (d.promised_minutes == 15)).sum()
    check("Window disagreement", "15 minute promise vs IST hour", mismatch, "Classify by IST")
    if not write_reports:
        return o
    audit = pd.DataFrame(
        checks, columns="table issue method original affected percent action".split()
    )
    audit["final"] = len(d)
    audit["validation"] = "checked"
    audit.to_csv(reports / "data_quality_audit.csv", index=False)
    (reports / "data_quality_summary.md").write_text(f"""# Delivered order audit

{n:,} records yield {len(d):,} deliveries from {d.ist.min()} to {d.ist.max()} IST.
Exact duplicates overlap repeated IDs. City and timezone checks overlap all statuses.
Tests precede cancellation and refund counts. Refunds adjust original orders.
App wall time inferred as IST from paired UTC duplicates and promise alignment.
{mismatch} delivery promises disagree with the night classification proxy.
No item quantity, separate promotion amount or cancellation charge is supplied.
""")
    return o
