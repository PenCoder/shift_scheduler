from dataclasses import dataclass
from pathlib import Path
import json
import pandas as pd

BASE = Path("plans")
BASE.mkdir(exist_ok=True)

def _key(year: int, month: int, name: str | None = None) -> str:
    stub = f"{year}-{month:02d}"
    if name:
        safe = "".join(ch for ch in name if ch.isalnum() or ch in ("-","_"," ")).strip().replace(" ", "_")
        stub += f"__{safe}"
    return stub

def _paths(key: str):
    return BASE / f"{key}.csv", BASE / f"{key}.json"

def save_plan(df: pd.DataFrame, year: int, month: int, name: str | None = None, settings: dict | None = None) -> str:
    key = _key(year, month, name)
    csv_path, meta_path = _paths(key)
    df.to_csv(csv_path, index=False)
    meta = {"year": year, "month": month, "settings": settings or {}}
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return key

@dataclass
class PlanMeta:
    key: str
    csv_path: Path
    meta_path: Path
    settings: dict | None
    df: pd.DataFrame | None

def list_plans() -> list[str]:
    return sorted(p.stem for p in BASE.glob("*.csv"))

def load_plan_meta(key: str) -> PlanMeta:
    csv_path, meta_path = _paths(key)
    df = pd.read_csv(csv_path) if csv_path.exists() else None
    settings = None
    if meta_path.exists():
        settings = json.loads(meta_path.read_text(encoding="utf-8")).get("settings")
    return PlanMeta(key=key, csv_path=csv_path, meta_path=meta_path, settings=settings, df=df)
