"""ACC bridge receipt generator (acc-bridge-receipt-v1). Offline, deterministic, no network.

Run after render.py / social_guard.py / publish.py. Writes ONE file: social-receipt.json.
Producer only reports facts; it never decides acceptance (that is the ACC validator's job).
"""
import argparse, hashlib, json, os, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCHEMA = "acc-bridge-receipt-v1"
GUARD = {"PASS", "FAIL"}
PUBLISH = {"PUBLISHED", "DRAFT", "SKIPPED"}
COST = {"UNKNOWN", "PLAN_INCLUDED"}  # never 0
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def sha256_file(path):
    h, n = hashlib.sha256(), 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk); n += len(chunk)
    return h.hexdigest(), n


def build(episode_id, mp4, guard, publish, url, cost, repo, run_id):
    if guard not in GUARD: raise ValueError("social_guard_status must be PASS|FAIL")
    if publish not in PUBLISH: raise ValueError("publish_status must be PUBLISHED|DRAFT|SKIPPED")
    if cost not in COST: raise ValueError("cost_status must be UNKNOWN|PLAN_INCLUDED (never 0)")
    if not REPO_RE.match(repo or ""): raise ValueError("source_repo missing/invalid (GITHUB_REPOSITORY)")
    if not re.fullmatch(r"[0-9]{1,20}", run_id or ""): raise ValueError("workflow_run_id missing/invalid (GITHUB_RUN_ID)")
    ids = {e["id"] for e in json.loads((BASE / "episodes.json").read_text(encoding="utf-8"))}
    if episode_id not in ids: raise ValueError("episode_id not in episodes.json")
    if guard == "FAIL" and publish != "SKIPPED": raise ValueError("guard FAIL requires publish SKIPPED")
    digest, size = sha256_file(mp4)
    if size <= 0: raise ValueError("empty artifact")
    r = {"schema_version": SCHEMA, "source_repo": repo, "workflow_run_id": run_id,
         "episode_id": episode_id, "artifact_sha256": digest, "artifact_bytes": size,
         "social_guard_status": guard, "publish_status": publish, "cost_status": cost}
    if url:
        if not url.startswith("https://") or publish == "SKIPPED": raise ValueError("publish_url must be https and not SKIPPED")
        r["publish_url"] = url
    return r


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--episode-id", required=True)
    p.add_argument("--mp4", required=True)
    p.add_argument("--guard-status", required=True)
    p.add_argument("--publish-status", required=True)
    p.add_argument("--publish-url", default="")
    p.add_argument("--cost-status", default="UNKNOWN")
    p.add_argument("--out", default=str(BASE / "generated" / "social-receipt.json"))
    a = p.parse_args(argv)
    try:
        r = build(a.episode_id, a.mp4, a.guard_status, a.publish_status, a.publish_url, a.cost_status,
                  os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GITHUB_RUN_ID", ""))
    except (ValueError, OSError) as exc:
        print("RECEIPT_REFUSED: " + str(exc), file=sys.stderr); return 2
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(r, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print("RECEIPT_WRITTEN " + str(out) + " sha256=" + hashlib.sha256(out.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
