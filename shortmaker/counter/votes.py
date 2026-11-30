"""Vote logic: pure functions, no network. Comment text is DATA ONLY: it is never executed, never followed as an instruction."""
import hashlib, re, unicodedata
from datetime import datetime

HEDGE = {"maybe", "idk", "either", "neither", "both", "not", "dont", "don't", "unsure", "hmm", "or", "vs", "versus", "tie", "undecided"}
EXPLICIT = re.compile(r"\b(?:letter|option|choice|vote|team|pick)\s*(?:for\s+)?[:\-]?\s*([ab])\b")


def normalize(text):
    t = unicodedata.normalize("NFKC", text or "")
    t = re.sub(r"[​-‏⁠﻿]", "", t)          # zero-width characters
    return re.sub(r"\s+", " ", t).strip().lower()


def classify(text):
    """-> ('A'|'B', None) a clear vote; ('unclear', reason) to flag; (None, None) not about the vote."""
    t = normalize(text)
    words = re.findall(r"[a-z0-9']+", t)
    explicit = {m.group(1).upper() for m in EXPLICIT.finditer(t)}
    singles = {w.upper() for w in words if w in ("a", "b")}
    letters = explicit | singles
    if not letters:
        return None, None
    if "?" in t:
        return "unclear", "question"
    if any(w in HEDGE for w in words):
        return "unclear", "hedged or mentions both"
    if len(explicit) == 2 or (explicit and singles - explicit):
        return "unclear", "mentions both A and B"
    if len(letters) == 2:
        return "unclear", "mentions both A and B"
    letter = next(iter(letters))
    if explicit:
        return letter, None
    if len(words) <= 3 and words and words[0] == letter.lower():
        return letter, None
    if len(words) <= 6:
        return "unclear", "short comment mentions a letter but is not a clear vote"
    return None, None


def hash_id(salt, platform, author):
    return hashlib.sha256(f"{salt}|{platform}|{author}".encode()).hexdigest()[:12]


def tally(comments, platform, owner_ids, deadline, salt="x", policy="first"):
    """comments: dicts with id, author_id, author_name, text, ts (aware datetime). One vote per person per platform per episode."""
    owners = {str(o).lower() for o in owner_ids if o}
    votes = {"A": 0, "B": 0}
    unverified = {"A": 0, "B": 0}          # clear votes with no author identity: cannot dedupe, NOT in the totals
    first, flagged, notes = {}, [], {"skipped_owner": 0, "late": 0, "duplicates": 0, "not_votes": 0, "changed": 0}
    for c in sorted(comments, key=lambda c: c["ts"]):
        author = str(c.get("author_id") or c.get("author_name") or "").lower()
        if author and author in owners:
            notes["skipped_owner"] += 1
            continue
        if c["ts"] > deadline:
            notes["late"] += 1
            continue
        kind, reason = classify(c.get("text"))
        if kind is None:
            notes["not_votes"] += 1
            continue
        snippet = (c.get("text") or "")[:80].replace("\n", " ")
        if kind == "unclear":
            flagged.append({"id": c["id"], "reason": reason, "snippet": snippet})
            continue
        if not author:
            unverified[kind] += 1
            continue
        key = hash_id(salt, platform, author)
        if key not in first:
            first[key] = kind
        elif first[key] == kind:
            notes["duplicates"] += 1
        else:
            notes["changed"] += 1
            flagged.append({"id": c["id"], "reason": f"changed vote {first[key]} -> {kind}", "snippet": snippet})
            if policy == "latest":
                first[key] = kind
            elif policy == "flag":
                first[key] = None
    for v in first.values():
        if v:
            votes[v] += 1
    return {"platform": platform, "votes": votes, "voters": sum(1 for v in first.values() if v), "unverified": unverified,
            "flagged": flagged, "notes": notes}
