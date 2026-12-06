"""Refresh data/repos_snapshot.json from the public GitHub REST API (zero external deps)."""
import datetime
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

OWNER = os.environ.get("GH_OWNER", "oktafianbp")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "repos_snapshot.json"

ENG_REPOS = {
    "industrial-3phase-motor-protection-scada",
    "power-grid-pdkb-and-solar-pv-engineering",
    "siemens-s7-1200-plc-automation-suite",
    "enterprise-manufacturing-cost-governance",
    "solar-iot-paddy-field-telemetry",
    "esp32-forest-fire-early-warning",
    "esp32-hydroponic-reservoir-telemetry",
    "iot-smart-parking-safety-telemetry",
}


def api_get(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "oktafianbp-portfolio-snapshot/1.0",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    repos = api_get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&sort=pushed")
    items = []
    for r in sorted(repos, key=lambda x: x.get("pushed_at") or "", reverse=True):
        if r.get("private"):
            continue
        name = r["name"]
        ci = {"name": "", "status": "none", "conclusion": "none", "updated_at": "", "url": ""}
        try:
            runs = api_get(f"https://api.github.com/repos/{OWNER}/{name}/actions/runs?per_page=1").get("workflow_runs", [])
            if runs:
                w = runs[0]
                ci = {
                    "name": w.get("name") or "",
                    "status": w.get("status") or "none",
                    "conclusion": w.get("conclusion") or "none",
                    "updated_at": w.get("updated_at") or "",
                    "url": w.get("html_url") or "",
                }
        except urllib.error.URLError:
            pass
        items.append({
            "name": name,
            "description": r.get("description") or "",
            "language": r.get("language") or "Markdown",
            "stars": int(r.get("stargazers_count") or 0),
            "forks": int(r.get("forks_count") or 0),
            "size_kb": int(r.get("size") or 0),
            "pushed_at": r.get("pushed_at") or "",
            "html_url": r.get("html_url") or "",
            "topics": r.get("topics") or [],
            "ci": ci,
        })

    with_ci = [x for x in items if x["ci"]["conclusion"] != "none"]
    passing_all = [x for x in with_ci if x["ci"]["conclusion"] == "success"]
    passing_eng = [x for x in items if x["name"] in ENG_REPOS and x["ci"]["conclusion"] == "success"]

    new_payload = {
        "schema_version": "1.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "owner": OWNER,
        "source": "github_actions_snapshot",
        "summary": {
            "public_repos": len(items),
            "engineering_repos": len(ENG_REPOS),
            "engineering_ci_passing": len(passing_eng),
            "active_workflows": len(with_ci),
            "workflows_passing": len(passing_all),
        },
        "repos": items,
    }

    # Avoid noisy timestamp-only commits when repository state is unchanged.
    if OUT_PATH.exists():
        old = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        if old.get("summary") == new_payload["summary"] and old.get("repos") == new_payload["repos"]:
            print("No repository changes detected; keeping existing repos_snapshot.json.")
            return 0

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(new_payload, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {OUT_PATH}: {new_payload['summary']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
