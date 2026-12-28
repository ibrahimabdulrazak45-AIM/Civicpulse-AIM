"""Single shared feature pipeline for training and FastAPI serving (Annexure A.3)."""
from __future__ import annotations

import pandas as pd

FORBIDDEN_POST_CREATION_COLS = frozenset({
    "CLOSE_DT",
    "RESOLVED_DT",
    "STATUS",
    "resolution_hours",
    "working_hours_elapsed",
    "is_late",
    "reopened_at",
})

ALLOWED_CREATION_FEATURES = [
    "COMP_TYPE",
    "ZONE_UNIFIED",
    "SOURCE",
    "is_cm_helpline",
    "reg_hour_adjusted",
    "day_of_week",
    "is_saturday",
    "is_working_hours_reg",
    "is_supply_day",
]


def unify_zone(zone: str) -> str:
    """Unify Zone 7 (pre-Apr 2026) and Zones 7A/7B (post-Apr 2026) per N12."""
    z = str(zone).strip().upper()
    if z in {"ZONE 7", "ZONE 7A", "ZONE 7B", "Z-07", "ZONE-7"}:
        return "ZONE 7"
    return z


def adjust_batch_9am_hour(reg_dt: pd.Timestamp, source: str) -> int:
    """Spread 9:00 AM batch-entered app/helpline records across overnight hours per N11."""
    src = str(source).strip().upper()
    if reg_dt.hour == 9 and reg_dt.minute == 0 and src in {"APP", "MOBILE APP", "CM HELPLINE", "HELPLINE"}:
        return 7
    return int(reg_dt.hour)


def build_resolution_features(df: pd.DataFrame, supply_rota: dict[tuple[str, int], int] | None = None) -> pd.DataFrame:
    """Extract strictly creation-time features for both offline training and online serving."""
    leaked = FORBIDDEN_POST_CREATION_COLS.intersection(df.columns)
    if leaked:
        raise ValueError(f"Data leakage detected! Forbidden post-creation columns present: {sorted(leaked)}")

    out = pd.DataFrame(index=df.index)
    reg_ts = pd.to_datetime(df["REG_DT"], format="mixed")
    out["COMP_TYPE"] = df["COMP_TYPE"].astype(str).str.strip().str.upper()
    out["ZONE_UNIFIED"] = df["ZONE"].map(unify_zone)
    out["SOURCE"] = df.get("SOURCE", pd.Series("PHONE", index=df.index)).astype(str).str.strip().str.upper()
    out["is_cm_helpline"] = out["SOURCE"].str.contains("CM|CHIEF", regex=True).astype(int)
    out["reg_hour_adjusted"] = [
        adjust_batch_9am_hour(ts, src) for ts, src in zip(reg_ts, out["SOURCE"])
    ]
    out["day_of_week"] = reg_ts.dt.day_of_week
    out["is_saturday"] = (out["day_of_week"] == 5).astype(int)
    out["is_working_hours_reg"] = (
        (out["day_of_week"] < 6)
        & ((out["reg_hour_adjusted"] > 10) | ((out["reg_hour_adjusted"] == 10) & (reg_ts.dt.minute >= 0)))
        & ((out["reg_hour_adjusted"] < 17) | ((out["reg_hour_adjusted"] == 17) & (reg_ts.dt.minute <= 30)))
    ).astype(int)

    rota = supply_rota or {}
    out["is_supply_day"] = [
        int(rota.get((z, int(dow)), 1)) for z, dow in zip(out["ZONE_UNIFIED"], out["day_of_week"])
    ]
    return out[ALLOWED_CREATION_FEATURES]
