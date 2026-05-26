"""Pillar 5: Separate intrinsic vs research state.

Splits the legacy `_meta.yaml` into:
  - `_meta.yaml`  — intrinsic holon state (what the holon IS)
  - `_kb.yaml`    — research representation state (what we KNOW about it)
  - `_kb_events.jsonl` — append-only provenance log

This module provides:
  - load_kb / write_kb / append_event
  - ensure_kb (creates an empty KB file with sane defaults)
  - kb_provenance (filter the event log)
  - kb_reconcile (merge two divergent draft KBs)
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Optional

import yaml


# ─── Filenames ────────────────────────────────────────────────
KB_FILE = "_kb.yaml"
EVENTS_FILE = "_kb_events.jsonl"


def _iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def kb_path(holon_path: Path) -> Path:
    return holon_path / KB_FILE


def events_path(holon_path: Path) -> Path:
    return holon_path / EVENTS_FILE


# ─── KB load / write ──────────────────────────────────────────
def default_kb() -> dict:
    now = _iso_now()
    return {
        "kb": {
            "schema_version": "5.0",
            "created": now,
            "last_modified": now,
            "language": "en",
            "sensitivity": "public",
            "verification_status": "ai-synthesized",
            "evidence_coverage": {
                "primary": 0,
                "secondary": 0,
                "datasets": 0,
                "ai_generated": 0,
            },
            "synthesis_state": {
                "last_synthesized": {},
                "pending_layers": [],
            },
            "research_questions_open": 0,
            "active_investigators": [],
            "trajectory_vector": "undetermined",
        }
    }


def load_kb(holon_path: Path) -> dict:
    fp = kb_path(holon_path)
    if not fp.exists():
        return {}
    try:
        with open(fp) as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError:
        return {}


def write_kb(holon_path: Path, kb: dict) -> None:
    fp = kb_path(holon_path)
    kb.setdefault("kb", {})["last_modified"] = _iso_now()
    tmp = fp.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(kb, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    os.replace(tmp, fp)


def ensure_kb(holon_path: Path) -> dict:
    """Create _kb.yaml with defaults if missing. Return the loaded KB."""
    fp = kb_path(holon_path)
    if not fp.exists():
        kb = default_kb()
        write_kb(holon_path, kb)
        return kb
    return load_kb(holon_path)


# ─── Event log ────────────────────────────────────────────────
def append_event(holon_path: Path, *, agent: str, action: str, target: str,
                 status: Optional[str] = None, **extra: Any) -> dict:
    """Append a single provenance event to _kb_events.jsonl (atomic append).

    Standard fields: ts, agent, action, target, status. Extra keys are passed through.
    """
    event: dict[str, Any] = {
        "ts": _iso_now(),
        "agent": agent,
        "action": action,
        "target": target,
    }
    if status is not None:
        event["status"] = status
    event.update(extra)

    fp = events_path(holon_path)
    fp.parent.mkdir(parents=True, exist_ok=True)
    # Append-mode is atomic for the line-write size on POSIX
    with open(fp, "a") as f:
        f.write(json.dumps(event) + "\n")
    return event


def read_events(holon_path: Path) -> Iterator[dict]:
    fp = events_path(holon_path)
    if not fp.exists():
        return
    with open(fp) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def provenance(holon_path: Path, *, since: Optional[str] = None,
              evidence_path: Optional[str] = None,
              agent: Optional[str] = None,
              action: Optional[str] = None) -> list[dict]:
    """Filter the event log."""
    results: list[dict] = []
    for ev in read_events(holon_path):
        if since and ev.get("ts", "") < since:
            continue
        if agent and ev.get("agent") != agent:
            continue
        if action and ev.get("action") != action:
            continue
        if evidence_path:
            based_on = ev.get("based_on") or []
            if evidence_path not in based_on and evidence_path != ev.get("target"):
                continue
        results.append(ev)
    return results


# ─── Migration / split ────────────────────────────────────────
INTRINSIC_KEYS = {
    "holon_id", "slug", "name", "holon_type", "holon_class", "type_code",
    "stage_of_complexity", "scale_code", "center_of_gravity_stage",
    "relations", "archetypal_mind", "stage", "drives",
    "holonic_integrity", "balance_multiplier", "cumulative_consciousness_index",
    "schema_version", "description", "domains", "exemplars",
    # legacy v3/v4 blocks (kept in _meta until migration v4→v5 strips them)
    "metabolic_dynamics", "evolutionary_dynamics", "drives_and_shadows",
    "teleological_polarity",
    "canonical_path", "primary_axis",
}


def split_meta_into_kb(meta: dict) -> tuple[dict, dict]:
    """Given a unified _meta.yaml dict, return (intrinsic_meta, kb_dict).

    Anything not in INTRINSIC_KEYS migrates into the kb side.
    """
    intrinsic: dict[str, Any] = {}
    research: dict[str, Any] = {}
    for k, v in meta.items():
        if k in INTRINSIC_KEYS:
            intrinsic[k] = v
        else:
            research[k] = v
    kb = default_kb()
    if research:
        kb["kb"]["legacy_fields"] = research
    return intrinsic, kb


def reconcile(kb_a: dict, kb_b: dict) -> dict:
    """Merge two divergent draft KBs.

    Strategy:
      - take the later last_modified
      - sum evidence_coverage entries
      - union pending_layers
      - union active_investigators
      - last_synthesized: keep latest timestamp per layer
    """
    a = kb_a.get("kb", {}) or {}
    b = kb_b.get("kb", {}) or {}
    out: dict[str, Any] = {}
    out["schema_version"] = a.get("schema_version") or b.get("schema_version") or "5.0"
    out["created"] = min(filter(None, [a.get("created"), b.get("created")]), default=_iso_now())
    out["last_modified"] = max(filter(None, [a.get("last_modified"), b.get("last_modified")]), default=_iso_now())
    out["language"] = a.get("language") or b.get("language") or "en"
    out["sensitivity"] = a.get("sensitivity") or b.get("sensitivity") or "public"
    out["verification_status"] = a.get("verification_status") or b.get("verification_status") or "ai-synthesized"

    # Sum coverage
    ec_a = a.get("evidence_coverage", {}) or {}
    ec_b = b.get("evidence_coverage", {}) or {}
    keys = set(ec_a) | set(ec_b)
    out["evidence_coverage"] = {k: int(ec_a.get(k, 0)) + int(ec_b.get(k, 0)) for k in keys}

    # Union pending_layers
    pl_a = a.get("synthesis_state", {}).get("pending_layers", []) or []
    pl_b = b.get("synthesis_state", {}).get("pending_layers", []) or []
    ls_a = a.get("synthesis_state", {}).get("last_synthesized", {}) or {}
    ls_b = b.get("synthesis_state", {}).get("last_synthesized", {}) or {}
    merged_ls: dict[str, str] = {}
    for k in set(ls_a) | set(ls_b):
        merged_ls[k] = max(filter(None, [ls_a.get(k), ls_b.get(k)]), default="")
    out["synthesis_state"] = {
        "pending_layers": sorted(set(pl_a) | set(pl_b)),
        "last_synthesized": merged_ls,
    }
    out["research_questions_open"] = max(
        int(a.get("research_questions_open", 0)),
        int(b.get("research_questions_open", 0)),
    )
    out["active_investigators"] = sorted(set(
        (a.get("active_investigators") or []) + (b.get("active_investigators") or [])
    ))
    out["trajectory_vector"] = a.get("trajectory_vector") or b.get("trajectory_vector") or "undetermined"
    return {"kb": out}
