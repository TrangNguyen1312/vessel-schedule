import json
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
OUT_FILE = DATA_DIR / "schedules.json"

def load_previous():
    if OUT_FILE.exists():
        return json.loads(OUT_FILE.read_text(encoding="utf-8"))
    return {"updated_at": None, "routes": {}}

def fetch_route(route: dict) -> list[dict]:
    raise NotImplementedError("Chưa gắn adapter cho hãng này")

def main():
    prev = load_previous()
    prev_routes = prev.get("routes", {})
    routes = json.loads(Path("scraper/routes.json").read_text(encoding="utf-8"))

    now = datetime.now(timezone.utc).isoformat()
    next_routes = {}

    for r in routes:
        key = f"{r['carrier']}:{r['pol']}-{r['pod']}"
        try:
            sailings = fetch_route(r)
            next_routes[key] = {
                **r,
                "status": "OK",
                "last_success_at": now,
                "sailings": sailings,
            }
        except Exception as e:
            old = prev_routes.get(key, {**r, "sailings": []})
            old["status"] = f"STALE: {type(e).__name__}"
            next_routes[key] = old

    payload = {"updated_at": now, "routes": next_routes}
    OUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
