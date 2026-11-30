#!/usr/bin/env python3
"""Hourly vote counter. READ-ONLY. Never replies, deletes, hides or posts. TikTok comes from a manual file you provide.
  python3 counter/run.py --config counter/config.json --episode 1 [--fixture-dir DIR]   (fixtures = offline test data)"""
import argparse, json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch, votes


def load_manual_tiktok(path, deadline):
    if not path or not os.path.exists(path):
        return None, ["TikTok counts not provided (send screenshots or counts before voting closes)"]
    with open(path) as f:
        d = json.load(f)
    return {"A": int(d["A"]), "B": int(d["B"]), "as_of": d.get("as_of"), "note": d.get("note", "manual count from screenshots")}, []


RULE = {"min_total": 20, "min_lead": 5}    # owner rule (2026-11-30): at least 20 votes AND a 5-vote lead, all platforms combined
NO_DEADLINE = datetime(2100, 1, 1, tzinfo=timezone.utc)


def decide(total, complete, rule=None):
    """Owner's winner rule. Only real counted votes go in; nothing is estimated. Result is a proposal for the owner to approve."""
    r = dict(RULE, **(rule or {}))
    n, lead = total["A"] + total["B"], abs(total["A"] - total["B"])
    need = []
    if n < r["min_total"]:
        need.append(f"{r['min_total'] - n} more vote(s) (have {n} of {r['min_total']})")
    if lead < r["min_lead"]:
        need.append(f"a lead of {r['min_lead']} (current lead {lead})")
    if not complete:
        need.append("every platform counted (see reasons above)")
    if need:
        return {"met": False, "leader": None, "needs": need, "rule": r}
    return {"met": True, "leader": "A" if total["A"] > total["B"] else "B", "needs": [], "rule": r}


def build_report(cfg, ep, now, getters=None):
    e = cfg["episodes"][str(ep)]
    deadline = datetime.fromisoformat(e["deadline"]) if e.get("deadline") else NO_DEADLINE
    owners = cfg.get("owner_ids", {})
    salt, policy = cfg.get("salt", "change-me"), cfg.get("policy", "first")
    g = getters or {"youtube": fetch.youtube_comments, "instagram": fetch.instagram_comments}
    rows, reasons = [], []
    if not e.get("instagram") and e.get("instagram_shortcode") and not getters:
        mid, st = fetch.find_ig_media(e["instagram_shortcode"])
        if mid:
            e["instagram"] = mid
        reasons += st
    for plat in ("youtube", "instagram"):
        vid = e.get(plat)
        if not vid:
            reasons.append(f"{plat}: no post id configured")
            continue
        comments, status = g[plat](vid)
        t = votes.tally(comments, plat, owners.get(plat, []), deadline, salt, policy)
        t["status"] = status
        if status:
            reasons += [f"{plat}: {s}" for s in status]
        if any(t["unverified"].values()):
            reasons.append(f"{plat}: {sum(t['unverified'].values())} clear votes had no author id and are NOT in the totals")
        rows.append(t)
    tk, tk_reasons = load_manual_tiktok(e.get("tiktok_manual"), deadline)
    reasons += [f"tiktok: {r}" for r in tk_reasons]
    total = {"A": sum(r["votes"]["A"] for r in rows) + (tk["A"] if tk else 0), "B": sum(r["votes"]["B"] for r in rows) + (tk["B"] if tk else 0)}
    closed = now > deadline
    status = "INCOMPLETE" if reasons else "COMPLETE"
    return {"episode": ep, "as_of": now.isoformat(), "deadline": deadline.isoformat(), "voting_closed": closed, "status": status,
            "reasons": reasons, "platforms": rows, "tiktok": tk, "combined": total,
            "decision": decide(total, status == "COMPLETE", cfg.get("winner_rule")), "winner_pending_owner_approval": True}


def render(rep):
    L = [f"Episode {rep['episode']} votes as of {rep['as_of']}  (" + ("no deadline: open until the rule is met" if rep['deadline'].startswith('2100') else f"deadline {rep['deadline']}, {'CLOSED' if rep['voting_closed'] else 'open'}") + ")",
         f"STATUS: {rep['status']}"]
    L += [f"  - {r}" for r in rep["reasons"]]
    for p in rep["platforms"]:
        L.append(f"{p['platform']:10s} A={p['votes']['A']}  B={p['votes']['B']}  voters={p['voters']}  flagged={len(p['flagged'])}  skipped_owner={p['notes']['skipped_owner']}")
    tk = rep["tiktok"]
    L.append(f"{'tiktok':10s} " + (f"A={tk['A']}  B={tk['B']}  ({tk['note']})" if tk else "NOT PROVIDED"))
    c = rep["combined"]
    L.append(f"COMBINED   A={c['A']}  B={c['B']}" + ("   (incomplete: do not treat as final)" if rep["status"] != "COMPLETE" else ""))
    d = rep["decision"]
    if d["met"]:
        L.append(f"RULE MET ({d['rule']['min_total']}+ votes, lead {d['rule']['min_lead']}+): {d['leader']} leads. PROPOSAL ONLY until the owner approves it.")
    else:
        L.append("NO WINNER YET. Still needs: " + "; ".join(d["needs"]))
    for p in rep["platforms"]:
        for f in p["flagged"][:10]:
            L.append(f"  flagged {p['platform']} {f['id']}: {f['reason']}: \"{f['snippet']}\"")
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True); ap.add_argument("--episode", type=int, required=True)
    a = ap.parse_args()
    with open(a.config) as f:
        cfg = json.load(f)
    print(render(build_report(cfg, a.episode, datetime.now(timezone.utc))))
