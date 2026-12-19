"""Refresh data/repos_snapshot.json and Atom feed.xml from public GitHub REST API."""
import datetime
import html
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
FEED_PATH = ROOT / "feed.xml"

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
        "User-Agent": "oktafianbp-portfolio-snapshot/1.1",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def write_atom_feed(payload: dict) -> None:
    updated = payload.get("generated_at") or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = []
    for rp in payload.get("repos", [])[:15]:
        if rp.get("private") or rp.get("name") == "cover-letter-studio":
            continue
        name = html.escape(rp.get("name", ""))
        url = html.escape(rp.get("html_url", ""))
        desc = html.escape(rp.get("description") or "Engineering repository update")
        pushed = html.escape(rp.get("pushed_at") or updated)
        ci_info = rp.get("ci") or {}
        ci_state = html.escape(f"{ci_info.get('name') or 'Workflow'}: {ci_info.get('conclusion') or 'none'}")
        entries.append(
            "  <entry>\n"
            f"    <title>{name} ({ci_state})</title>\n"
            f"    <link href=\"{url}\"/>\n"
            f"    <id>{url}#{pushed}</id>\n"
            f"    <updated>{pushed}</updated>\n"
            f"    <summary>{desc}</summary>\n"
            "  </entry>"
        )
    atom = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        '  <title>Oktafian Bayu Prakosa Engineering &amp; CI Telemetry Feed</title>\n'
        '  <link href="https://oktafianbp.github.io/feed.xml" rel="self"/>\n'
        '  <link href="https://oktafianbp.github.io/"/>\n'
        f'  <updated>{html.escape(updated)}</updated>\n'
        '  <id>https://oktafianbp.github.io/</id>\n'
        '  <author><name>Oktafian Bayu Prakosa, S.T.</name></author>\n'
        + "\n".join(entries)
        + "\n</feed>\n"
    )
    FEED_PATH.write_text(atom, encoding="utf-8")


def main():
    if "--feed-only" in sys.argv and OUT_PATH.exists():
        write_atom_feed(json.loads(OUT_PATH.read_text(encoding="utf-8")))
        print(f"Regenerated {FEED_PATH} from existing snapshot.")
        return 0

    repos = api_get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&sort=pushed")
    items = []
    for r in sorted(repos, key=lambda x: x.get("pushed_at") or "", reverse=True):
        if r.get("private") or r.get("name") == "cover-letter-studio":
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
        "schema_version": "1.1",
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

    if OUT_PATH.exists():
        old = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        if old.get("summary") == new_payload["summary"] and old.get("repos") == new_payload["repos"]:
            if not FEED_PATH.exists():
                write_atom_feed(old)
            print("No repository changes detected; keeping existing repos_snapshot.json.")
            return 0

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(new_payload, indent=2) + "\n", encoding="utf-8")
    write_atom_feed(new_payload)
    print(f"Updated {OUT_PATH} and {FEED_PATH}: {new_payload['summary']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
