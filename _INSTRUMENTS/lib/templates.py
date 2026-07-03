"""Template rendering — Jinja2-based template engine for holon scaffolding."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional

try:
    from jinja2 import Environment, FileSystemLoader, StrictUndefined
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False
    Environment = None

from .paths import templates_dir
from .taxonomy import scale_codes, type_codes, quadrants


def _ist_now() -> str:
    """Return IST timestamp."""
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime("%Y-%m-%dT%H:%M:%S%z")


class TemplateRenderer:
    """Renders templates from _INSTRUMENTS/templates/."""

    def __init__(self):
        if not HAS_JINJA:
            raise RuntimeError("Jinja2 is required. pip install jinja2")
        self.env = Environment(
            loader=FileSystemLoader(str(templates_dir())),
            keep_trailing_newline=True,
            undefined=StrictUndefined,
        )

    def render_holon_root(self, holon_path: Path, ctx: dict) -> dict:
        """Render all root synthesis docs for a holon. Returns dict of filename → content."""
        ctx = self._enrich_ctx(ctx)
        files = {}
        for tpl_name in [
            "holon/base/_meta.yaml.j2",
            "holon/base/_PROFILE.md.j2",
            "holon/base/_NARRATIVE_ARC.md.j2",
            "holon/base/_RELATIONS.md.j2",
            "holon/base/_INTEGRAL_COHERENCE.md.j2",
            "holon/base/_OPEN_QUESTIONS.md.j2",
            "holon/base/_INDEX.md.j2",
            "holon/base/_TIMELINE.yaml.j2",
            # ── Stratification templates (per 08.8.33 §4 — J-STRAT-6, J-STRAT-7) ──
            "holon/base/_STRATIFIED_INFLUENCES.md.j2",
            "holon/base/_SYNTHESIS_COORDINATION.md.j2",
        ]:
            tpl = self.env.get_template(tpl_name)
            content = tpl.render(**ctx)
            outname = Path(tpl_name).name.replace(".j2", "")
            files[outname] = content
        return files

    def render_timeline(self, ctx: dict) -> dict:
        """Render _TIMELINE.yaml for a holon. Returns {'_TIMELINE.yaml': content}."""
        ctx = self._enrich_ctx(ctx)
        tpl = self.env.get_template("holon/base/_TIMELINE.yaml.j2")
        content = tpl.render(**ctx)
        return {"_TIMELINE.yaml": content}

    def render_quadrant_docs(self, quadrant: str, ctx: dict) -> dict:
        """Render quadrant overview docs."""
        ctx = {**self._enrich_ctx(ctx),
               "quadrant": quadrant,
               "quadrant_lower": quadrant.lower(),
               "quadrant_focus": quadrants().get(quadrant, {}).get("focus", "")}
        files = {
            "_OVERVIEW.md": self.env.get_template("quadrant/_OVERVIEW.md.j2").render(**ctx),
            "_super/_OVERVIEW.md": self.env.get_template("quadrant/_super_OVERVIEW.md.j2").render(**ctx),
            "_focal/_OVERVIEW.md": self.env.get_template("quadrant/_focal_OVERVIEW.md.j2").render(**ctx),
        }
        return files

    def render_synthesis_docs(self, ctx: dict) -> dict:
        """Render 5_Synthesis docs."""
        ctx = self._enrich_ctx(ctx)
        files = {}
        for tpl_name in [
            "synthesis/_SHADOW_ANALYSIS.md.j2",
            "synthesis/_ARCHETYPAL_MIND_REPORT.md.j2",
        ]:
            tpl = self.env.get_template(tpl_name)
            content = tpl.render(**ctx)
            outname = Path(tpl_name).name.replace(".j2", "")
            files[outname] = content
        return files

    def render_evidence_docs(self, ctx: dict) -> dict:
        """Render evidence index docs."""
        ctx = self._enrich_ctx(ctx)
        files = {
            "_INDEX.md": self.env.get_template("evidence/_INDEX.md.j2").render(**ctx),
            "_PROVENANCE.md": self.env.get_template("evidence/_PROVENANCE.md.j2").render(**ctx),
        }
        return files

    def render_aspect_docs(self, ctx: dict) -> dict:
        """Render aspect-level synthesis docs (requires aspect, quadrant in ctx)."""
        ctx = self._enrich_ctx(ctx)
        ctx["aspect_lower"] = ctx["aspect"].lower().replace(" ", "-")
        files = {
            "_OVERVIEW.md": self.env.get_template("aspect/_OVERVIEW.md.j2").render(**ctx),
            "_DIAGNOSIS_SYNTHESIS.md": self.env.get_template("aspect/_DIAGNOSIS_SYNTHESIS.md.j2").render(**ctx),
        }
        return files

    def _enrich_ctx(self, ctx: dict) -> dict:
        """Add timestamp + canonical defaults."""
        out = dict(ctx)
        out.setdefault("timestamp", _ist_now())
        out.setdefault("aliases", [])
        return out


def write_files(base_dir: Path, files: dict, overwrite: bool = False) -> list:
    """Write a dict of {relative_path: content} into base_dir. Returns list of paths written."""
    written = []
    for rel, content in files.items():
        full = base_dir / rel
        if full.exists() and not overwrite:
            continue
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(content, encoding="utf-8")
        written.append(str(full))
    return written
