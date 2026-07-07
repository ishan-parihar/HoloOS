#!/usr/bin/env python3
"""holos — HoloOS CLI. Research OS for collective actualization."""

import argparse
import json
import sys
import shutil
from pathlib import Path
import yaml
import inquirer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.paths import find_repo_root, TOP_LEVEL_DIRS, QUADRANT_NAMES
from lib.holon import discover_holons, find_holon_by_id, derive_holon_id, normalize_all_holon_ids
from lib.taxonomy import scale_codes, type_codes, stage_codes, get_placement, load_taxonomy
from lib import scaffold as sc
from lib import manifest as mf
from lib.infer_state import infer_holon_state, infer_all_holons
from lib.cache import TreeCache
from lib.compare import compare_holons, compare_to_stage_baseline, find_global_gaps
from lib.cascade import cascade_reparent, cascade_delete, cascade_propagate_state
from lib.plugin import get_registry
from lib import octave_scaffold as osf
from lib import vault as va
from lib import ontology as onto
from lib import harness as hr
from lib.metrics import compute_all_metrics
from lib import archetype as arch
from lib import attractor as attr
from lib import archetype_lens as lens
from lib import topological_risk as trisk
from lib import dimension_scaling as dscaling
from lib import graph as hgraph

# ─── Output helpers ───────────────────────────────────────────
def green(s):  return f"\033[32m{s}\033[0m"
def red(s):    return f"\033[31m{s}\033[0m"
def yellow(s): return f"\033[33m{s}\033[0m"
def cyan(s):   return f"\033[36m{s}\033[0m"
def bold(s):   return f"\033[1m{s}\033[0m"
def dim(s):    return f"\033[2m{s}\033[0m"

def out(data, as_json=False):
    if as_json:
        print(json.dumps(data, indent=2, default=str))
    elif isinstance(data, str):
        print(data)
    elif isinstance(data, list):
        for item in data:
            print(item)

# ─── init ─────────────────────────────────────────────────────
def cmd_init(args):
    root = Path.cwd()
    print(bold(f"Initializing HoloOS at {root}"))
    for d in TOP_LEVEL_DIRS:
        (root / d).mkdir(exist_ok=True)
        print(f"  ✓ {d}/")
    (root / "_INSTRUMENTS" / "manifests").mkdir(parents=True, exist_ok=True)
    # _RESEARCH/ structure
    for rd in ["investigations", "briefings", "stage_slices", "comparisons"]:
        (root / "_RESEARCH" / rd).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ _RESEARCH/{rd}/")
    print(green("\n✅ HoloOS structure created."))
    print("Next: holos apply _INSTRUMENTS/manifests/cosmic_chain.yaml")

# ─── create-holon ─────────────────────────────────────────────
def cmd_create_holon(args):
    repo = find_repo_root()
    from lib import scaffold as sc  # import scaffold module
    type_name = args.type_name
    placement = get_placement(type_name)
    quadrant = placement.get("quadrant")

    # ── Scale-type validation ──
    tc = type_codes()
    # Find type_code entry by matching type_name to T-code name (case-insensitive)
    matched_tc = None
    for code, info in tc.items():
        if code == args.type:
            matched_tc = info; break
    if matched_tc:
        valid = matched_tc.get("valid_scales", [])
        if valid and args.scale not in valid:
            print(red(f"❌ Scale {args.scale} is not valid for type {args.type} ({matched_tc['name']})"))
            print(yellow(f"   Valid scales: {', '.join(valid)}"))
            return 1

    if placement.get("special") == "root":
        from lib.paths import vault_dir
        parent_path = vault_dir()
    elif args.parent:
        # BUG 2 fix: --parent accepts holon_id OR filesystem path
        ph = find_holon_by_id(args.parent)
        if not ph:
            # Try as a filesystem path
            parent_candidate = Path(args.parent)
            if not parent_candidate.is_absolute():
                parent_candidate = repo / args.parent
            if parent_candidate.exists() and (parent_candidate / "_meta.yaml").exists():
                from lib.holon import Holon
                ph = Holon(parent_candidate)
            else:
                print(red(f"❌ Parent not found: {args.parent}"))
                print(yellow(f"   Tried holon_id lookup and path lookup."))
                print(yellow(f"   Tip: use 'holos list' to see existing holon_ids, or pass a directory path."))
                sys.exit(1)
        if placement.get("special") == "theater":
            parent_path = ph.path / "_Theaters"
        else:
            q = args.in_quadrant or placement.get("quadrant", "LR")
            ud = args.under_dir or placement.get("under_dir", "Things")
            parent_path = ph.path / "_sub" / q / ud
    else:
        print(red(f"❌ --parent required for type '{type_name}'")); return 1

    parent_path.mkdir(parents=True, exist_ok=True)
    target = parent_path / args.slug
    if target.exists() and not args.force:
        print(red(f"❌ Already exists: {target.relative_to(repo)}. Use --force.")); return 1

    holon_path, ops = sc.scaffold_holon(
        parent_path=parent_path, slug=args.slug, name=args.name,
        holon_type=type_name, scale_code=args.scale, type_code=args.type,
        dry_run=args.dry_run,
        # ── New 4-axis coordinate fields (per 08.8.19 Gap 4, 08.8.20) ──
        density=getattr(args, 'density', None),
        sub_density=getattr(args, 'sub_density', None),
        collectivity=getattr(args, 'collectivity', None),
        realm=getattr(args, 'realm', None),
        octave=getattr(args, 'octave', None),
    )
    # Use the scaffold's holon_id (which may be the new format if density was provided)
    from lib.holon import derive_holon_id as _derive_id
    if getattr(args, 'density', None) is not None:
        # New format — the scaffold computed it
        from lib.frequency import FrequencyCoordinate
        oct_val = getattr(args, 'octave', None) or "N"
        d_val = args.density
        s_val = getattr(args, 'sub_density', None) or 1
        c_val = getattr(args, 'collectivity', None) or 0.0
        r_val = getattr(args, 'realm', None) or "Gross"
        realm_code = r_val[0] if r_val else "G"
        holon_id = f"H.{oct_val}.D{d_val}.S{s_val}.C{int(c_val)}.R{realm_code}.{args.slug.lower().replace('_', '-').replace(' ', '-')}"
    else:
        holon_id = _derive_id(args.scale, args.type, args.slug, quadrant)

    if args.dry_run:
        _print_dry_run(ops, repo, args.json)
        return

    if args.json:
        out({"holon_id": holon_id, "path": str(holon_path.relative_to(repo))}, as_json=True)
    else:
        print(green(f"✅ {holon_id}"))
        print(f"   {holon_path.relative_to(repo)}")
        dirs  = sum(1 for k,_,_ in ops if k=="dir")
        files = sum(1 for k,_,_ in ops if k=="file")
        print(dim(f"   {dirs} dirs, {files} files"))

    # Auto-compute metabolic state if --compute flag is set
    if getattr(args, 'compute', False) and not args.dry_run:
        h = find_holon_by_id(holon_id)
        if h:
            # Write density to _meta.yaml if --density was specified
            if getattr(args, 'density', None):
                h.meta["density"] = args.density
                write_meta(h.path, h.meta)
            from lib.attractor import AttractorField
            from lib.health import write_health_to_meta
            from lib.shadow import compute_shadow
            from lib.ray_center import compute_ray_center
            from lib.specialization import compute_specialization
            AttractorField.compute(h).write_to_meta(h, agent="holos-cli")
            write_health_to_meta(h, agent="holos-cli")
            sc = compute_shadow(h); h.meta["shadow_config"] = sc.to_dict(); write_meta(h.path, h.meta)
            rc = compute_ray_center(h); h.meta["ray_center"] = rc.to_dict(); write_meta(h.path, h.meta)
            sp = compute_specialization(h); h.meta["specialization"] = sp.to_dict(); write_meta(h.path, h.meta)
            print(green(f"   ✓ Auto-computed: attractor, health, shadow, ray, specialization"))

# ─── apply ────────────────────────────────────────────────────
def cmd_apply(args):
    path = Path(args.manifest)
    if not path.exists():
        print(red(f"❌ Manifest not found: {path}")); return 1

    print(bold(f"{'[DRY RUN] ' if args.dry_run else ''}Applying {path.name}..."))
    results = mf.apply_manifest(path, dry_run=args.dry_run)

    if args.json:
        out(results, as_json=True); return

    created = skipped = errors = 0
    for r in results:
        if r["status"] == "created":
            print(green(f"  ✅ {r['holon_id']}") + dim(f"  {r['path']}"))
            created += 1
        elif r["status"] == "dry_run":
            print(cyan(f"  ○  {r['holon_id']}") + dim(f"  {r['path']}  ({r['ops_count']} ops)"))
            created += 1
        elif r["status"] == "skipped":
            print(dim(f"  –  {r['slug']} (exists)"))
            skipped += 1
        else:
            print(red(f"  ❌ {r['slug']}: {r.get('message','')}"))
            errors += 1

    label = "Would create" if args.dry_run else "Created"
    print(f"\n{label}: {created}  Skipped: {skipped}  Errors: {errors}")

# ─── move ─────────────────────────────────────────────────────
def cmd_move(args):
    import shutil
    from lib.holon import write_meta, compute_canonical_path
    repo = find_repo_root()
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    new_parent = find_holon_by_id(args.new_parent)
    if not new_parent:
        print(red(f"❌ New parent not found: {args.new_parent}")); return 1

    placement = get_placement(holon.holon_type)
    if placement.get("special") == "theater":
        dest_parent = new_parent.path / "_Theaters"
    else:
        q = placement.get("quadrant", "LR")
        ud = placement.get("under_dir", "Things")
        dest_parent = new_parent.path / "_sub" / q / ud
    dest_parent.mkdir(parents=True, exist_ok=True)
    dest = dest_parent / holon.path.name

    if dest.exists():
        print(red(f"❌ Target exists: {dest.relative_to(repo)}")); return 1

    shutil.move(str(holon.path), str(dest))
    m = dict(holon.meta)
    m["relations"]["vertical"]["canonical_parent"] = new_parent.holon_id
    m["relations"]["vertical"]["canonical_path"] = compute_canonical_path(dest)
    write_meta(dest, m)
    print(green(f"✅ Moved {holon.holon_id} → {new_parent.holon_id}"))
    print(dim("   Run: holos refresh"))

# ─── delete ───────────────────────────────────────────────────
def cmd_delete(args):
    import shutil
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    if not args.yes:
        print(yellow(f"⚠️  Delete {holon.relative_path} ({holon.holon_id})?"))
        if input("   Type DELETE to confirm: ") != "DELETE":
            print("Aborted."); return
    shutil.rmtree(holon.path)
    print(green(f"✅ Deleted {holon.holon_id}"))

# ─── add-aspect ───────────────────────────────────────────────
def cmd_add_aspect(args):
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    ops = sc.add_aspect(holon.path, args.aspect, args.quadrant)
    if not ops:
        print(yellow(f"⚠️  Aspect '{args.aspect}' already exists"))
    else:
        print(green(f"✅ Added aspect '{args.aspect}' to {holon.holon_id} / {args.quadrant}"))
        print(dim(f"   {sum(1 for k,_,_ in ops if k=='dir')} dirs, {sum(1 for k,_,_ in ops if k=='file')} files"))

# ─── relate ───────────────────────────────────────────────────
def cmd_relate(args):
    from lib.holon import write_meta
    h1 = find_holon_by_id(args.id1)
    h2 = find_holon_by_id(args.id2)
    if not h1: print(red(f"❌ Not found: {args.id1}")); return 1
    if not h2: print(red(f"❌ Not found: {args.id2}")); return 1

    rel_type = args.rel_type
    m1 = dict(h1.meta)
    sem = m1.setdefault("relations", {}).setdefault("semantic", {})

    if rel_type == "comparative_pair":
        pairs = sem.setdefault("comparative_pairs", [])
        entry = {"id": h2.holon_id, "focus": args.focus or ""}
        if not any(p.get("id") == h2.holon_id for p in pairs):
            pairs.append(entry)
    elif rel_type == "manifestation":
        mani = m1.setdefault("relations", {}).setdefault("manifestation", {})
        manifests = mani.setdefault("manifests", [])
        entry = {"holon_id": h2.holon_id, "scale": h2.scale_code}
        if not any(p.get("holon_id") == h2.holon_id for p in manifests):
            manifests.append(entry)
    else:
        lst = sem.setdefault(rel_type, [])
        entry = {"id": h2.holon_id}
        if entry not in lst:
            lst.append(entry)

    write_meta(h1.path, m1)
    print(green(f"✅ Related {h1.holon_id} --[{rel_type}]--> {h2.holon_id}"))

# ─── query ────────────────────────────────────────────────────
def cmd_query(args):
    from lib import query as qmod
    from lib.state_machine import find_by_phase
    results = qmod.query(
        scale=args.scale, type_code=args.type, holon_type=args.holon_type,
        stage_cog=args.stage, dark_addiction=args.dark_addiction,
        dark_allergy=args.dark_allergy, golden_addiction=args.golden_addiction,
        golden_allergy=args.golden_allergy, parent=args.parent, tier=args.tier,
        conscious_will=getattr(args, "conscious_will", None),
        distortion_mode=getattr(args, "distortion_mode", None),
        transition_state=getattr(args, "transition_state", None),
        teleological_polarity=getattr(args, "teleological_polarity", None),
        drives_momentum=getattr(args, "drives_momentum", None),
        qim_s=getattr(args, "qim_s", None),
        pathology=getattr(args, "pathology", None),
        scale_transition=getattr(args, "scale_transition", None),
    )
    lesser_phase = getattr(args, "lesser_phase", None)
    greater_phase = getattr(args, "greater_phase", None)
    if lesser_phase:
        results = find_by_phase(results, "lesser", lesser_phase)
    if greater_phase:
        results = find_by_phase(results, "greater", greater_phase)

    aspect = getattr(args, "aspect", None)
    if aspect:
        from lib import kb as kbmod
        filtered = []
        query = aspect.lower()
        for h in results:
            kb = kbmod.load_kb(h.path)
            if not kb:
                continue
            # Search values only (not YAML keys or structure) to avoid false positives
            def _search_values(obj, q):
                if isinstance(obj, str):
                    return q in obj.lower()
                if isinstance(obj, dict):
                    return any(_search_values(v, q) for v in obj.values())
                if isinstance(obj, list):
                    return any(_search_values(v, q) for v in obj)
                return False
            if _search_values(kb, query):
                filtered.append(h)
        results = filtered

    if args.json:
        out([{"holon_id": h.holon_id, "name": h.name, "path": str(h.relative_path)}
             for h in results], as_json=True)
        return
    if not results:
        print(yellow("No matches.")); return
    print(bold(f"Matches: {len(results)}\n"))
    for h in results:
        print(f"  {cyan(h.holon_id):55s} {h.name} ({h.holon_type})")

# ─── find ─────────────────────────────────────────────────────
def cmd_find(args):
    term = args.term.lower()
    matches = []
    for h in discover_holons():
        if (term in h.name.lower() or term in h.slug or
                term in h.holon_type or term in h.holon_id):
            matches.append(h)
    if not matches:
        print(yellow("No matches.")); return
    for h in matches:
        print(f"  {cyan(h.holon_id):55s} {h.name}")

# ─── status ───────────────────────────────────────────────────
def cmd_status(args):
    repo = find_repo_root()
    holons = list(discover_holons())
    by_scale, by_type = {}, {}
    for h in holons:
        by_scale[h.scale_code] = by_scale.get(h.scale_code, 0) + 1
        by_type[h.holon_type]  = by_type.get(h.holon_type, 0) + 1

    if args.json:
        out({"total": len(holons), "by_scale": by_scale, "by_type": by_type}, as_json=True)
        return

    print(bold(f"\nHoloOS — {repo}\n"))
    print(f"  Total holons: {bold(str(len(holons)))}")
    print(f"\n  By scale:")
    for s, c in sorted(by_scale.items()):
        sname = scale_codes().get(s, {}).get("name", "?")
        print(f"    {s} ({sname}): {c}")
    print(f"\n  By type (top 10):")
    for t, c in sorted(by_type.items(), key=lambda x: -x[1])[:10]:
        print(f"    {t}: {c}")

# ─── info ─────────────────────────────────────────────────────
def cmd_info(args):
    """[DEPRECATED] Use `holos holograph <id> --intra 0 --extra 0 --density headings` instead."""
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    if args.json:
        out(h.meta, as_json=True); return
    print(bold(f"\n{h.name}"))
    print(f"  ID:      {cyan(h.holon_id)}")
    print(f"  Type:    {h.holon_type}  Scale: {h.scale_code}")
    print(f"  Path:    {h.relative_path}")
    print(f"  Parent:  {h.canonical_parent or '(root)'}")
    stage = h.meta.get("stage", {})
    cog_list = stage.get("center_of_gravity") or []
    cog = ", ".join(cog_list) or "—"
    
    # Resolve tier(s) dynamically from taxonomy
    tiers = []
    for s in cog_list:
        if s in stage_codes():
            tiers.append(stage_codes()[s].get("tier", "—"))
    tier_str = ", ".join(sorted(list(set(tiers)))) or "—"
    print(f"  CoG:     {cog}  Tier: {tier_str}")
    
    # Metabolic & Evolutionary Dynamics
    metabolic = h.meta.get("metabolic_dynamics", {})
    ev_dyn = h.meta.get("evolutionary_dynamics", {})
    drives_sh = h.meta.get("drives_and_shadows", {}) or {}
    
    cw = metabolic.get("conscious_will_matrix", "—")
    dist = metabolic.get("contact_boundary", {}).get("distortion_mode", "—")
    ts = ev_dyn.get("structural_frame_change_status", {}).get("transition_state", "—")
    tp = ev_dyn.get("teleological_polarity", {}).get("dominant_orientation", "—")
    
    print(f"  Metabolic: Will={cw}  Distortion Mode={dist}")
    print(f"  Evolution: Transition={ts}  Polarity={tp}")

    # Drives
    drives = drives_sh.get("drives", {})
    d_vec = drives.get("primary_vector", "—")
    d_mom = drives.get("momentum", "—")
    d_ine = drives.get("inertia", "—")
    print(f"  Drives:    Vector={d_vec}  Momentum={d_mom}  Inertia={d_ine}")
    
    # Shadows
    shadows = drives_sh.get("shadows", {}) or {}
    # Dark Addictions & Allergies
    da_stages = []
    dy_stages = []
    fractures = shadows.get("submergent_structural_fractures", []) or []
    for f in fractures:
        if not isinstance(f, dict):
            continue
        stage_val = f.get("originating_stage")
        if f.get("distortion_type") == "addiction" and stage_val:
            da_stages.append(stage_val)
        elif f.get("distortion_type") == "allergy" and stage_val:
            dy_stages.append(stage_val)
            
    # Golden Addictions & Allergies
    ga_stages = []
    gy_stages = []
    horizon = shadows.get("emergent_potential_horizon", []) or []
    for h_item in horizon:
        if not isinstance(h_item, dict):
            continue
        stage_val = h_item.get("target_stage")
        mech = h_item.get("resistance_mechanism")
        if (mech == "substitution" or "addiction" in h_item.get("id", "").lower()) and stage_val:
            ga_stages.append(stage_val)
        elif (mech in ("isolation", "desacralizing", "rationalization") or "allergy" in h_item.get("id", "").lower()) and stage_val:
            gy_stages.append(stage_val)
            
    if da_stages: print(f"  Dark Addictions:   {', '.join(sorted(list(set(da_stages))))}")
    if dy_stages: print(f"  Dark Allergies:    {', '.join(sorted(list(set(dy_stages))))}")
    if ga_stages: print(f"  Golden Addictions: {', '.join(sorted(list(set(ga_stages))))}")
    if gy_stages: print(f"  Golden Allergies:  {', '.join(sorted(list(set(gy_stages))))}")

# ─── list ─────────────────────────────────────────────────────
def cmd_list(args):
    holons = list(discover_holons())
    if args.scale: holons = [h for h in holons if h.scale_code == args.scale]
    if args.type:  holons = [h for h in holons if h.type_code == args.type]
    if args.json:
        out([{"holon_id": h.holon_id, "name": h.name} for h in holons], as_json=True)
        return
    print(bold(f"Holons: {len(holons)}\n"))
    for h in sorted(holons, key=lambda x: x.holon_id):
        print(f"  {cyan(h.holon_id):55s} {h.name}")

# ─── tree ─────────────────────────────────────────────────────
def cmd_tree(args):
    holons = list(discover_holons())
    by_parent = {}
    for h in holons:
        by_parent.setdefault(h.canonical_parent, []).append(h)
    all_ids = {h.holon_id for h in holons}

    def print_tree(parent_id, depth=0):
        for child in sorted(by_parent.get(parent_id, []), key=lambda x: x.holon_id):
            print(f"{'  ' * depth}{cyan(child.holon_id)} — {child.name}")
            print_tree(child.holon_id, depth + 1)

    roots = [h for h in holons if not h.canonical_parent or h.canonical_parent not in all_ids]
    for r in sorted(roots, key=lambda x: x.holon_id):
        print(f"{cyan(r.holon_id)} — {r.name}")
        print_tree(r.holon_id, 1)

# ─── validate ─────────────────────────────────────────────────
def cmd_validate(args):
    from lib import validate as vmod
    print(bold("Validating..."))
    report = vmod.validate_repo()
    if not report.issues:
        print(green("✅ All validations passed.")); return 0
    for issue in report.issues:
        print(f"  {issue}")
    print(f"\n{bold('Summary:')} {len(report.errors)} errors, {len(report.warnings)} warnings")
    return 0 if report.ok else 1

# ─── audit ────────────────────────────────────────────────────
def cmd_audit(args):
    from lib import audit as amod
    print(bold("Auditing..."))
    audits = amod.run_audit(write_per_holon=True)
    cov = amod.write_global_coverage(audits)
    man = amod.write_global_manifest(audits)
    repo = find_repo_root()
    print(green(f"✅ {len(audits)} holons audited"))
    print(f"   {cov.relative_to(repo)}")
    print(f"   {man.relative_to(repo)}")

# ─── refresh ──────────────────────────────────────────────────
_STAGE_MIGRATION = {"physical": "L1", "nascent": "L1", "molecular": "L1", "atomic": "L1",
                     "cellular": "L2", "organism": "L3", "social": "L4", "rational": "L5a",
                     "vision-logic": "L5b", "psychic": "L6a", "subtle": "L6b", "causal": "L7",
                     "non-dual": "L8"}

def _migrate_stage_values(m: dict) -> bool:
    """Migrate old descriptive stage names to L-code format. Returns True if changed."""
    changed = False
    # Top-level center_of_gravity_stage
    cogs = m.get("center_of_gravity_stage")
    if cogs and cogs in _STAGE_MIGRATION:
        m["center_of_gravity_stage"] = _STAGE_MIGRATION[cogs]
        changed = True
    # stage.center_of_gravity list
    stage = m.get("stage", {})
    cog = stage.get("center_of_gravity", [])
    if cog:
        new_cog = [_STAGE_MIGRATION.get(c, c) for c in cog]
        if new_cog != cog:
            stage["center_of_gravity"] = new_cog
            changed = True
    return changed


def cmd_refresh(args):
    from lib.holon import write_meta, compute_canonical_path
    from lib.synthesis import update_stage_heatmaps
    from lib.search import SearchIndex
    from lib.validate import parse_frontmatter
    n = 0
    db_path = str(find_repo_root() / ".holos_index.db")
    try:
        from lib.embeddings import embed_query, dimensions
        has_embeddings = True
    except ImportError:
        has_embeddings = False
    with SearchIndex(db_path) as index:
        for h in discover_holons():
            m = dict(h.meta)
            _migrate_stage_values(m)
            if "relations" in m and "vertical" in m["relations"]:
                m["relations"]["vertical"]["canonical_path"] = compute_canonical_path(h.path)
            if m.get("scale_code") and m.get("type_code") and m.get("slug"):
                p = get_placement(m.get("holon_type", ""))
                m["holon_id"] = derive_holon_id(m["scale_code"], m["type_code"], m["slug"], p.get("quadrant"))
            write_meta(h.path, m)
            update_stage_heatmaps(h)
            
            content_parts = []
            for state_file in ["matrix_state.yaml", "potentiator_state.yaml", "catalyst_state.yaml", 
                               "experience_state.yaml", "significator_state.yaml", "transformation_state.yaml",
                               "great_way_state.yaml", "choice_state.yaml"]:
                sf = h.path / state_file
                if sf.exists():
                    try:
                        with open(sf) as f:
                            data = yaml.safe_load(f)
                        if isinstance(data, dict):
                            for key in ["description", "state_label", "function", "label"]:
                                if key in data and isinstance(data[key], str) and len(data[key]) > 10:
                                    content_parts.append(data[key])
                            for v in data.values():
                                if isinstance(v, dict) and "description" in v and isinstance(v["description"], str) and len(v["description"]) > 10:
                                    content_parts.append(v["description"])
                    except Exception:
                        pass
            
            if content_parts:
                full_content = "\n\n".join(content_parts)
                embedding = None
                if has_embeddings:
                    try:
                        embedding = embed_query(full_content[:8192])
                    except Exception:
                        pass
                index.add_document(h.holon_id, full_content, embedding=embedding)
            n += 1
        
        theory_dir = find_repo_root() / "_THEORY"
        if theory_dir.exists():
            for md_file in theory_dir.rglob("*.md"):
                try:
                    content = md_file.read_text()
                    if content.startswith("---"):
                        _, content = content.split("---", 2)[1:]
                    rel_path = md_file.relative_to(find_repo_root())
                    doc_id = f"THEORY/{rel_path.with_suffix('').as_posix()}"
                    embedding = None
                    if has_embeddings:
                        try:
                            embedding = embed_query(content[:8192])
                        except Exception:
                            pass
                    index.add_document(doc_id, content, embedding=embedding)
                except Exception:
                    pass
        
        print(green(f"✅ {n} holons refreshed"))

# ─── check (all-in-one) ───────────────────────────────────────
def cmd_check(args):
    cmd_refresh(args)
    rc = cmd_validate(args)
    cmd_audit(args)

    from lib.validate import run_structural_validation
    structural_issues = run_structural_validation()
    structural_errors = [i for i in structural_issues if i.severity == "error"]
    if structural_issues:
        print(bold("\n── Structural validation ──"))
        for i in structural_issues:
            sym = {"error": "❌", "warning": "⚠️ ", "info": "ℹ️ "}.get(i.severity, "•")
            print(f"  {sym}[{i.rule}] {i.path}: {i.message}")
        if structural_errors:
            rc = 1

    return rc


# ─── state ────────────────────────────────────────────────────────────────────

def cmd_state(args):
    """Show current lesser and greater cycle phase for a holon."""
    from lib.state_machine import get_current_state, LESSER_PHASES, GREATER_PHASES
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    if args.collapsed:
        from lib.placement import resolve_placement
        placement = resolve_placement(holon)
        print()
        print(placement.detailed())
        print()
        return 0

    state = get_current_state(holon.path)
    lesser = state.get("lesser_phase", "dormant")
    greater = state.get("greater_phase", "significator-forming")
    updated = state.get("updated_at", "—")

    li = LESSER_PHASES.index(lesser) if lesser in LESSER_PHASES else -1
    gi = GREATER_PHASES.index(greater) if greater in GREATER_PHASES else -1

    print(f"\n{bold(holon.name)} ({holon.holon_id})")
    print(f"  Lesser cycle ({li+1}/{len(LESSER_PHASES)}): {cyan(lesser)}")
    print(f"  Greater cycle ({gi+1}/{len(GREATER_PHASES)}): {cyan(greater)}")
    print(f"  Updated: {dim(updated)}")

    if args.json:
        out(state, as_json=True)
    return 0


# ─── goldilocks (v4.0+ QIM + Goldilocks Zone inspection) ─────

def cmd_goldilocks(args):
    """[DEPRECATED] Use `holos holograph <id> --include health,great_way` instead."""
    """Show v4.0+ QIM and Goldilocks Zone state for a holon."""
    from lib.state_machine import infer_scale_transition_status
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    meta = holon.meta
    qim = meta.get("quantum_isomorphism", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}

    n  = qim.get("boundary_depth_n", "—")
    l  = qim.get("symmetry_geometry_l", "—")
    ml = qim.get("relational_alignment_ml", "—")
    ms = qim.get("polarity_ms", "—")

    cc   = gz.get("contact_boundary_coupling_cc", "—")
    dphi = gz.get("environmental_catalyst_delta_phi", "—")
    ires = gz.get("resonance_intensity_i_res", "—")
    gam  = gz.get("gamma_scaling_constant", "—")
    cc_min = gz.get("coupling_threshold_min", 0.2)
    cc_max = gz.get("coupling_threshold_max", 0.8)
    patho = gz.get("pathology_state", "undetermined")

    inf_status = infer_scale_transition_status(meta)

    subshell_info = {}
    taxonomy_dir = find_repo_root() / "_INSTRUMENTS" / "schemas" / "taxonomy"
    qim_file = taxonomy_dir / "qim_subshells.yaml"
    if qim_file.exists():
        import yaml as _yaml
        raw = _yaml.safe_load(qim_file.read_text(encoding="utf-8")) or {}
        subshells = raw.get("subshells", {}) or {}
        subshell_info = subshells.get(l, {})

    cc_interp = ""
    if isinstance(cc, (int, float)):
        try:
            cc_f = float(cc)
            cc_min_f = float(cc_min)
            cc_max_f = float(cc_max)
            if cc_f < cc_min_f:
                cc_interp = f"BELOW threshold ({cc_min_f}) — isolation risk"
            elif cc_f > cc_max_f:
                cc_interp = f"ABOVE threshold ({cc_max_f}) — confluence risk"
            else:
                mid = (cc_min_f + cc_max_f) / 2
                if cc_f < mid:
                    cc_interp = f"balanced (slightly below midpoint {mid:.2f})"
                elif cc_f > mid:
                    cc_interp = f"balanced (slightly above midpoint {mid:.2f})"
                else:
                    cc_interp = "at midpoint — ideal coupling"
            cc_interp = f"Cc={cc_f:.3f} → {cc_interp}"
        except (TypeError, ValueError):
            cc_interp = f"Cc={cc}"
    else:
        cc_interp = f"Cc={cc}"

    if args.json:
        out({
            "holon_id": holon.holon_id,
            "name": holon.name,
            "quantum_isomorphism": qim,
            "goldilocks_zone": {
                **gz,
                "inferred_scale_transition_status": inf_status,
                "cc_interpretation": cc_interp,
            },
            "subshell_archetype": subshell_info,
        }, as_json=True)
        return 0

    print(bold(f"\n{holon.name} ({holon.holon_id})"))
    print(bold("── Quantum Isomorphism Model (QIM) ──"))
    print(f"  boundary_depth_n (n):           {n}")
    print(f"  symmetry_geometry_l (l):         {l}")
    if subshell_info:
        sname = subshell_info.get("name", "—")
        sdesc = subshell_info.get("description", "—")
        print(f"    └─ Subshell archetype:        {sname} — {sdesc}")
    print(f"  relational_alignment_ml (ml):    {ml}")
    print(f"  polarity_ms (ms):                {ms}")

    print(bold("\n── Goldilocks Zone ──"))
    print(f"  {cc_interp}")
    print(f"  delta_phi (\u0394\u03a6):                  {dphi}")
    print(f"  i_res (I_res):                   {ires}")
    print(f"  gamma (\u03b3):                       {gam}")
    print(f"  coupling_threshold_min (Cc_min):  {cc_min}")
    print(f"  coupling_threshold_max (Cc_max):  {cc_max}")
    print(f"  pathology_state:                  {patho}")
    print(f"  scale_transition_status:           {inf_status}  (inferred)")

    return 0


# ─── metrics (canonical four-drive metric computation) ────────

def cmd_metrics(args):
    """Compute and display canonical four-drive metrics for a holon."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    meta = holon.meta
    m = compute_all_metrics(meta)

    if args.json:
        out({"holon_id": holon.holon_id, "name": holon.name, **m}, as_json=True)
        return 0

    # Color-code states
    def gz_color(s):
        return green(s) if s == "optimal" else (yellow(s) if s == "sub_optimal" else red(s))
    def pz_color(s):
        return green(s) if s == "optimal" else (yellow(s) if s == "polarizing" else red(s))

    print(bold(f"\n{holon.name} ({holon.holon_id})"))
    print(bold("── Four-Drive Metrics (Docs 06/07) ──"))
    print()
    print(bold("  Reservoirs:"))
    r = m["reservoirs"]
    print(f"    Matrix (M):           {r['M']:.4f}")
    print(f"    Potentiator (P):      {r['P']:.4f}")
    print(f"    Catalyst flux (C):    {r['C']:.4f}")
    print(f"    Experience flux (E):  {r['E']:.4f}")
    print()
    print(bold("  Latent Parameters:"))
    print(f"    η_M (efficiency):     {m['eta_M']:.4f}")
    print(f"    η_P (conductance):    {m['eta_P']:.4f}")
    print(f"    cos(θ_alignment):     {m['cos_theta']:.4f}")
    print()
    print(bold("  Derived Ratios:"))
    print(f"    Ω_A (resistance):     {m['omega_A']:.4f}")
    print(f"    σ_C (conductance):    {m['sigma_C']:.4f}")
    print(f"    ∇Ψ (gradient):        {m['nabla_psi']:.4f}")
    print()
    print(bold("  Horizontal Drives:"))
    print(f"    A_z (Agency):         {m['Az']:.2f}  — boundary resistance")
    print(f"    C_z (Communion):      {m['Cz']:.2f}  — field conductance")
    print(f"    B_H (balance):        {m['Bh']:.4f}")
    print()
    print(bold("  Vertical Drives:"))
    print(f"    G_z (Agape):          {m['Gz']:.2f}  [{gz_color(m['Gz_state'])}]  — integrative coherence")
    print(f"    P_z (Eros):           {m['Pz']:.2f}  [{pz_color(m['Pz_state'])}]  — transcendental tension")
    print(f"    B_V (balance):        {m['Bv']:.4f}")
    print()
    print(bold("  Unified Health:"))
    print(f"    G_z × P_z / 100:     {m['total_health']:.2f}")
    print()
    return 0


def cmd_metrics_batch(args):
    """Compute metrics dashboard across all holons."""
    holons = list(discover_holons())
    results = []
    for h in holons:
        m = compute_all_metrics(h.meta)
        results.append({
            "holon_id": h.holon_id,
            "name": h.name,
            "Gz": m["Gz"],
            "Pz": m["Pz"],
            "Gz_state": m["Gz_state"],
            "Pz_state": m["Pz_state"],
            "total_health": m["total_health"],
        })

    if args.json:
        out({"total": len(results), "holons": results}, as_json=True)
        return 0

    if not results:
        print(yellow("No holons found."))
        return 0

    total = len(results)
    avg_gz = sum(r["Gz"] for r in results) / total
    avg_pz = sum(r["Pz"] for r in results) / total
    gz_states = {}
    pz_states = {}
    for r in results:
        gz_states[r["Gz_state"]] = gz_states.get(r["Gz_state"], 0) + 1
        pz_states[r["Pz_state"]] = pz_states.get(r["Pz_state"], 0) + 1

    print(bold(f"\nMetrics Dashboard — {total} holons\n"))
    print(bold("  Summary:"))
    print(f"    Avg G_z: {avg_gz:.2f}    Avg P_z: {avg_pz:.2f}")
    print()
    print(bold("  G_z States:"))
    for state, count in sorted(gz_states.items()):
        color_fn = green if state == "optimal" else (yellow if state == "sub_optimal" else red)
        print(f"    {color_fn(state):30s} {count}")
    print(bold("  P_z States:"))
    for state, count in sorted(pz_states.items()):
        color_fn = green if state == "optimal" else (yellow if state == "polarizing" else red)
        print(f"    {color_fn(state):30s} {count}")
    print()
    print(bold("  Per-Holon:"))
    for r in sorted(results, key=lambda x: x["holon_id"]):
        gz_c = green if r["Gz_state"] == "optimal" else (yellow if r["Gz_state"] == "sub_optimal" else red)
        pz_c = green if r["Pz_state"] == "optimal" else (yellow if r["Pz_state"] == "polarizing" else red)
        gz_str = f"{r['Gz']:.1f}"
        pz_str = f"{r['Pz']:.1f}"
        print(f"    {cyan(r['holon_id']):55s} Gz={gz_c(gz_str):12s} Pz={pz_c(pz_str):12s} health={r['total_health']:.2f}")

    return 0


def cmd_ontology_show(args):
    """Show ontological position and coordinate system for a holon."""
    from lib.dimension_scaling import compute_dimension_value
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    meta = holon.meta
    tetra = meta.get("tetra_coordinates") or {}
    octave_id = meta.get("octave_id")
    octave_level = meta.get("octave_level")

    pos = onto.OntologicalPosition(
        tetra_coordinates=tetra,
        octave_id=octave_id,
        octave_level=octave_level,
    )

    density = pos.density or "—"
    ray = pos.ray or "—"
    qim_shell = pos.qim_shell_abbr or "—"
    coupling = pos.coupling_mode or "—"
    process = pos.process_name or "—"

    payload = {
        "holon_id": holon.holon_id,
        "name": holon.name,
        "tetra_coordinates": tetra,
        "octave_id": octave_id,
        "octave_level": octave_level,
        "density": density,
        "ray": ray,
        "qim_shell": qim_shell,
        "coupling_mode": coupling,
        "process_name": process,
        "scale_code": pos.scale_code,
    }

    if ray and ray != "—" and isinstance(ray, str):
        iid = {}
        for dim_name in ["UL", "UR", "LL", "LR"]:
            iid[dim_name] = compute_dimension_value(dim_name, pos.octave_level or 1)
        payload["iid_dimension_scaling"] = iid

    if args.json:
        out(payload, as_json=True)
        return 0

    print(bold(f"\n{holon.name} ({holon.holon_id})"))
    print(bold("── Ontological Position ──"))
    print(f"  Tetra-coordinates:  UL={cyan(str(tetra.get('UL','—')))}  UR={cyan(str(tetra.get('UR','—')))}  LL={cyan(str(tetra.get('LL','—')))}  LR={cyan(str(tetra.get('LR','—')))}")
    print(f"  Octave:             {octave_id or '—'}  Level: {octave_level or '—'}")
    print(f"  Density:            {cyan(str(density))}")
    print(f"  Ray:                {cyan(ray)}")
    print(f"  QIM Shell:          {cyan(qim_shell)}")
    print(f"  Coupling Mode:      {cyan(coupling)}")
    print(f"  Process Name:       {cyan(process)}")
    print(f"  Scale Code:         {cyan(pos.scale_code)}")

    if payload.get("iid_dimension_scaling"):
        print(bold("\n── IID Dimension Scaling ──"))
        for dim, val in payload["iid_dimension_scaling"].items():
            print(f"  {dim:4s}: {val:.4f}")

    return 0


def cmd_evidence_list(args):
    """List _Evidence/ directory contents for a holon."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    ev_dir = holon.path / "_Evidence"
    if not ev_dir.exists():
        if args.json:
            out({"holon_id": holon.holon_id, "files": []}, as_json=True)
        else:
            print(yellow(f"No _Evidence/ directory for {holon.holon_id}"))
        return 0

    import os
    files = []
    for root, dirs, fnames in os.walk(ev_dir):
        # Skip staging dir
        dirs[:] = [d for d in dirs if d != ".staging"]
        for fname in fnames:
            fpath = Path(root) / fname
            rel = fpath.relative_to(ev_dir)
            stat = fpath.stat()
            files.append({
                "path": str(rel),
                "type": fpath.suffix.lstrip(".") or "unknown",
                "size_bytes": stat.st_size,
                "modified": stat.st_mtime,
            })

    if args.json:
        out({"holon_id": holon.holon_id, "file_count": len(files), "files": files}, as_json=True)
        return 0

    if not files:
        print(yellow(f"No evidence files for {holon.holon_id}"))
        return 0

    print(bold(f"\nEvidence for {holon.name} ({holon.holon_id}) — {len(files)} files\n"))
    for f in sorted(files, key=lambda x: x["path"]):
        from datetime import datetime
        mod = datetime.fromtimestamp(f["modified"]).strftime("%Y-%m-%d %H:%M")
        size = f["size_bytes"]
        if size >= 1024 * 1024:
            size_str = f"{size / (1024*1024):.1f}M"
        elif size >= 1024:
            size_str = f"{size / 1024:.1f}K"
        else:
            size_str = f"{size}B"
        print(f"  {cyan(f['path']):50s} {f['type']:10s} {size_str:>8s}  {dim(mod)}")

    return 0


def cmd_transition(args):
    """Execute a cycle phase transition for a holon."""
    from lib.state_machine import transition_phase
    from lib.holon import load_meta, write_meta
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    meta = load_meta(holon.path)
    ok, logs = transition_phase(
        holon.path, meta,
        cycle=args.cycle,
        to_phase=args.to,
        reason=getattr(args, "reason", ""),
        dry_run=getattr(args, "dry_run", False),
    )
    for line in logs:
        print(line)
    if not ok:
        return 1
    if not getattr(args, "dry_run", False):
        # Persist reservoir/metrics updates back to _meta.yaml
        write_meta(holon.path, meta)
        print(green(f"✅ Transition applied."))
    return 0


def cmd_timeline(args):
    """Show _TIMELINE.yaml events and/or phase-change history for a holon."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    # ── Timeline snapshot at a specific date ─────────────────────
    if getattr(args, "at", None):
        from lib.temporal_query import at_time
        result = at_time(holon.path, args.at)
        if result.get("event_count", 0) == 0:
            print(f"No events recorded at {args.at} for {holon.holon_id}.")
            return 0
        print(f"\n{bold(holon.name)} — Snapshot at {cyan(args.at)}\n")
        print(f"  Events to date: {result['event_count']}")
        if result.get("current_era"):
            print(f"  Current era: {cyan(result['current_era'])}")
        print()
        for ev in result.get("events", []):
            sig = "●" * int(ev.get("significance", 0) * 5) + "○" * (5 - int(ev.get("significance", 0) * 5))
            print(f"  {dim(ev.get('date', ''))}  {bold(ev.get('title', ''))}")
            if ev.get("description"):
                print(f"       {ev['description']}")
            if ev.get("era"):
                print(f"       Era: {ev['era']} | Type: {ev.get('event_type', '')} | {sig}")
            print()
        if args.json:
            out(result, as_json=True)
        return 0

    # ── Timeline events in a date range ──────────────────────────
    if getattr(args, "range", None):
        from lib.temporal_query import during_range
        start, end = args.range
        events = during_range(holon.path, start, end)
        if not events:
            print(f"No events in range {start} to {end} for {holon.holon_id}.")
            return 0
        print(f"\n{bold(holon.name)} — Events {start} to {end} ({len(events)} events)\n")
        for ev in events:
            sig = "●" * int(ev.get("significance", 0) * 5) + "○" * (5 - int(ev.get("significance", 0) * 5))
            print(f"  {dim(ev.get('date', ''))}  {bold(ev.get('title', ''))}")
            if ev.get("description"):
                print(f"       {ev['description']}")
            if ev.get("era"):
                print(f"       Era: {ev['era']} | Type: {ev.get('event_type', '')} | {sig}")
            print()
        if args.json:
            out(events, as_json=True)
        return 0

    # ── Merged sub-holon sources ─────────────────────────────────
    if getattr(args, "sub_holons", False):
        from lib.timeline import read_timeline_v2
        frontmatter, events = read_timeline_v2(holon.path)
        sources = frontmatter.get("sub_holon_sources", [])
        merged = frontmatter.get("total_sub_holon_events_merged", 0)
        depth = frontmatter.get("compilation_depth", 0)
        print(f"\n{bold(holon.name)} — Sub-holon sources\n")
        print(f"  Compilation depth: {cyan(str(depth))}")
        print(f"  Sub-holon sources: {cyan(str(len(sources)))}")
        print(f"  Total events merged: {cyan(str(merged))}")
        if sources:
            print()
            for s in sources:
                hid = s.get("holon_id", s.get("id", "?"))
                ev_count = s.get("events_merged", 0)
                print(f"    {cyan(hid)}: {ev_count} events")
        if args.json:
            out({"frontmatter": frontmatter, "event_count": len(events)}, as_json=True)
        return 0

    # ── Evolution trend analysis ────────────────────────────────
    if getattr(args, "evolve", None):
        from lib.temporal_query import evolution_vector
        start, end = args.evolve
        result = evolution_vector(holon.path, start, end)
        if result.get("total_events", 0) == 0:
            print(f"No evolution data in range {start} to {end} for {holon.holon_id}.")
            return 0
        print(f"\n{bold(holon.name)} — Evolution {result.get('period_start', start)} to {result.get('period_end', end)}\n")
        phase_count = len(result.get("phase_transitions", []))
        shift_count = len(result.get("shifts", []))
        print(f"  Phase transitions: {cyan(str(phase_count))}")
        print(f"  Shifts: {cyan(str(shift_count))}")
        print(f"  Total events: {result.get('total_events', 0)}")
        if result.get("trend_summary"):
            print(f"\n  Trend: {result['trend_summary']}")
        if result.get("phase_transitions"):
            print(f"\n  Phase transitions:")
            for pt in result["phase_transitions"]:
                print(f"    {dim(pt.get('date', ''))}  {pt.get('from', '?')} {cyan(pt.get('to', '?'))}")
        if args.json:
            out(result, as_json=True)
        return 0

    # ── Show _TIMELINE.yaml events ──────────────────────────────
    if getattr(args, "events", False):
        from lib.timeline import read_timeline, get_eras
        events = read_timeline(holon.path)
        if not events:
            print(f"No _TIMELINE.yaml events for {holon.holon_id}.")
            return 0

        eras = get_eras(events)
        print(f"\n{bold(holon.name)} — Timeline ({len(events)} events)\n")
        if eras:
            era_line = ", ".join(f"{e['era']} ({e['start']}–{e['end']})" for e in eras)
            print(f"  Eras: {cyan(era_line)}")
            print()

        for ev in events:
            sig = "●" * int(ev.significance * 5) + "○" * (5 - int(ev.significance * 5))
            print(f"  {dim(ev.date)}  {bold(ev.title)}")
            if ev.description:
                print(f"       {ev.description}")
            if ev.era:
                print(f"       Era: {ev.era} | Type: {ev.event_type} | {sig}")
            print()

        if args.json:
            out([e.to_dict() for e in events], as_json=True)
        return 0

    # ── Show phase-change history (existing behavior) ────────────
    from lib.state_machine import read_history
    cycle = getattr(args, "cycle", "lesser")
    events = read_history(holon.path, cycle)
    if not events:
        print(f"No {cycle}-cycle history recorded for {holon.holon_id}.")
        return 0

    print(f"\n{bold(holon.name)} — {cycle} cycle history ({len(events)} events)\n")
    for ev in events:
        ts = ev.get("ts", "")[:19].replace("T", " ")
        print(f"  {dim(ts)}  {ev.get('from','?')} → {cyan(ev.get('to','?'))}")
        if ev.get("reason"):
            print(f"    {dim(ev['reason'])}")

    if args.json:
        out(events, as_json=True)
    return 0


def cmd_compile_timeline(args):
    """Sync _TIMELINE.yaml data into _meta.yaml temporal block."""
    from lib.timeline import compile_timeline_sync, compile_timeline_recursive
    holon_id = getattr(args, "holon_id", None)

    if holon_id:
        holon = find_holon_by_id(holon_id)
        if not holon:
            print(red(f"❌ Not found: {holon_id}")); return 1

        depth = getattr(args, "depth", 0)
        if depth > 0:
            result = compile_timeline_recursive(holon.path, depth=depth, dry_run=args.dry_run)
            children_raw = result.get("children_compiled", 0)
            children_count = len(children_raw) if isinstance(children_raw, list) else children_raw
            merged_count = result.get("sub_holon_events_merged", 0)
            child_sources = result.get("child_sources", [])
            print(f"\n{bold(holon.name)} — Recursive compilation (depth={depth})")
            print(f"  Children compiled: {cyan(str(children_count))}")
            print(f"  Sub-holon events merged: {cyan(str(merged_count))}")
            if child_sources:
                print(f"  Child sources:")
                for cs in child_sources:
                    name = cs.get("name", cs.get("id", "?"))
                    ev_count = cs.get("events_merged", 0)
                    print(f"    {dim(name)}: {ev_count} events")
            print()

        result = compile_timeline_sync(holon.path, dry_run=args.dry_run)
        if result["changed"]:
            print(f"  {cyan(holon.holon_id)}: temporal block updated")
            if args.dry_run:
                print(f"    {result['changes']}")
        else:
            print(f"  {holon.holon_id}: already in sync")
    else:
        changed_count = 0
        depth = getattr(args, "depth", 0)
        for holon in discover_holons():
            if depth > 0:
                r_result = compile_timeline_recursive(holon.path, depth=depth, dry_run=args.dry_run)
                r_children_raw = r_result.get("children_compiled", 0)
                r_children = len(r_children_raw) if isinstance(r_children_raw, list) else r_children_raw
                r_merged = r_result.get("sub_holon_events_merged", 0)
                if r_children > 0 or r_merged > 0:
                    print(f"  {cyan(holon.holon_id)}: depth={depth}, children={r_children}, merged={r_merged}")

            result = compile_timeline_sync(holon.path, dry_run=args.dry_run)
            if result["changed"]:
                changed_count += 1
                print(f"  {cyan(holon.holon_id)}: temporal block updated")
                if args.dry_run:
                    print(f"    {result['changes']}")
        if changed_count == 0:
            print("All holons already in sync.")
        else:
            print(green(f"\n✅ {changed_count} holon(s) updated."))

    if not args.dry_run:
        print(green("✅ _meta.yaml temporal blocks synced."))


# ─── bridge / motif (Pillar 4) ─────────────────────────────────
def cmd_bridge(args):
    """Add a typed bridge edge between two holons."""
    from lib import bridges as br
    ok, msg = br.add_bridge(
        source_id=args.source,
        target_id=args.target,
        bridge_type=args.type,
        motif_ref=getattr(args, "motif", None),
        isomorphism_strength=getattr(args, "strength", "medium"),
        what_is_preserved=getattr(args, "preserved", "") or "",
        what_is_transformed=getattr(args, "transformed", "") or "",
        confidence=getattr(args, "confidence", 0.5),
        established_by=getattr(args, "established_by", "ai-draft"),
    )
    if args.json:
        out({"ok": ok, "message": msg}, as_json=True)
    else:
        print(green(msg) if ok else red(msg))
    return 0 if ok else 1


def cmd_bridge_list(args):
    """List bridges (optionally filtered by holon and/or type)."""
    from lib import bridges as br
    rows = br.list_bridges(getattr(args, "holon_id", None), bridge_type=getattr(args, "type", None))
    if args.json:
        out(rows, as_json=True)
        return 0
    if not rows:
        print(dim("No bridges found."))
        return 0
    for r in rows:
        print(f"  {r['source']} --[{cyan(r['type'])}]--> {r['target']}  "
              f"({r.get('directionality','?')}, conf={r.get('confidence')})")
    return 0


def cmd_motif_list(args):
    """List all motif holons."""
    from lib import bridges as br
    motifs = br.discover_motifs()
    if args.json:
        out([{"id": m.holon_id, "slug": m.slug, "name": m.name} for m in motifs], as_json=True)
        return 0
    if not motifs:
        print(dim("No motifs scaffolded yet. Run: holos motif seed"))
        return 0
    for m in motifs:
        print(f"  {cyan(m.holon_id)}  {m.name}")
    return 0


def cmd_motif_show(args):
    """Show a motif and all its instances."""
    from lib import bridges as br
    motif = br.find_motif(args.motif_id)
    if not motif:
        print(red(f"Motif not found: {args.motif_id}"))
        return 1
    instances = br.list_motif_instances(args.motif_id)
    payload = {
        "id": motif.holon_id,
        "name": motif.name,
        "description": motif.meta.get("description", ""),
        "domains": motif.meta.get("domains", []),
        "exemplars": motif.meta.get("exemplars", []),
        "instance_count": len(instances),
        "instances": instances,
    }
    if args.json:
        out(payload, as_json=True)
        return 0
    print(bold(f"Motif: {motif.name}  ({motif.holon_id})"))
    print(f"  Description: {motif.meta.get('description','')}")
    if motif.meta.get("domains"):
        print(f"  Domains: {', '.join(motif.meta['domains'])}")
    if motif.meta.get("exemplars"):
        print("  Exemplars:")
        for ex in motif.meta["exemplars"]:
            print(f"    - {ex}")
    print(f"  Instances ({len(instances)}):")
    for inst in instances:
        print(f"    - {inst}")
    return 0


def cmd_motif_instantiate(args):
    """Mark a holon as an instance of a motif."""
    from lib import bridges as br
    ok, msg = br.instantiate_motif(
        args.motif_id,
        args.holon_id,
        confidence=getattr(args, "confidence", 0.5),
        what_is_preserved=getattr(args, "preserved", "") or "",
        what_is_transformed=getattr(args, "transformed", "") or "",
    )
    if args.json:
        out({"ok": ok, "message": msg}, as_json=True)
    else:
        print(green(msg) if ok else red(msg))
    return 0 if ok else 1


def cmd_motif_seed(args):
    """Scaffold all 11 seed motifs from motif_seed_library.yaml."""
    from lib import bridges as br
    results = br.seed_motifs()
    created = sum(1 for ok, _ in results if ok)
    skipped = sum(1 for ok, _ in results if not ok)
    if args.json:
        out({"created": created, "skipped": skipped, "details": [{"ok": ok, "msg": msg} for ok, msg in results]}, as_json=True)
        return 0
    for ok, msg in results:
        print(green(msg) if ok else yellow(msg))
    print(bold(f"Done: {created} created, {skipped} skipped."))
    return 0


def cmd_motif_emerging(args):
    """List motifs/bridges flagged as ai-draft and not yet reviewed."""
    from lib.holon import discover_holons
    emerging = []
    for h in discover_holons():
        for b in h.meta.get("relations", {}).get("semantic", {}).get("bridges", []) or []:
            if b.get("established_by") == "ai-draft":
                emerging.append({
                    "source": h.holon_id,
                    "target": b.get("target"),
                    "type": b.get("type"),
                    "confidence": b.get("confidence"),
                })
    if args.json:
        out(emerging, as_json=True)
        return 0
    if not emerging:
        print(dim("No emerging (ai-draft) bridges awaiting review."))
        return 0
    for r in emerging:
        print(f"  [{yellow('draft')}] {r['source']} --[{r['type']}]--> {r['target']}  conf={r['confidence']}")
    return 0


# ─── kb / provenance (Pillar 5) ───────────────────────────────
def cmd_kb_show(args):
    """Show the research-state KB for a holon."""
    from lib import kb as kbmod
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1
    kb = kbmod.load_kb(h.path)
    if not kb:
        print(dim(f"No _kb.yaml for {h.holon_id}. Run: holos kb init {h.holon_id}"))
        return 0
    if args.json:
        out(kb, as_json=True)
    else:
        print(yaml.safe_dump(kb, sort_keys=False, default_flow_style=False))
    return 0


def cmd_kb_init(args):
    """Create _kb.yaml with sane defaults for a holon."""
    from lib import kb as kbmod
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1
    if kbmod.kb_path(h.path).exists() and not args.force:
        print(yellow(f"_kb.yaml already exists for {h.holon_id} (use --force to overwrite)"))
        return 1
    kb = kbmod.default_kb()
    kbmod.write_kb(h.path, kb)
    kbmod.append_event(h.path, agent=args.agent, action="initialized", target="_kb.yaml")
    print(green(f"Initialized _kb.yaml for {h.holon_id}"))
    return 0


def cmd_kb_split(args):
    """Split legacy _meta.yaml into intrinsic _meta + research _kb."""
    from lib import kb as kbmod
    from lib.holon import write_meta, load_meta, discover_holons
    targets = []
    if args.holon_id:
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}"))
            return 1
        targets = [h]
    else:
        targets = list(discover_holons())

    split_count = 0
    for h in targets:
        if kbmod.kb_path(h.path).exists() and not args.force:
            continue
        intrinsic, kb = kbmod.split_meta_into_kb(h.meta)
        if args.dry_run:
            print(dim(f"DRY: would split {h.holon_id}  →  {len(kb['kb'])} kb keys"))
            split_count += 1
            continue
        write_meta(h.path, intrinsic)
        kbmod.write_kb(h.path, kb)
        kbmod.append_event(h.path, agent=args.agent, action="kb-split", target="_kb.yaml",
                           source="_meta.yaml")
        split_count += 1
        print(green(f"Split: {h.holon_id}"))
    print(bold(f"Done: {split_count} holons split."))
    return 0


def cmd_kb_event(args):
    """Append a provenance event to a holon's _kb_events.jsonl."""
    from lib import kb as kbmod
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1
    extra = {}
    if args.based_on:
        extra["based_on"] = args.based_on.split(",")
    if args.layer:
        extra["layer"] = args.layer
    ev = kbmod.append_event(
        h.path,
        agent=args.agent,
        action=args.action,
        target=args.target,
        status=args.status,
        **extra,
    )
    if args.json:
        out(ev, as_json=True)
    else:
        print(green(f"Logged: {ev['ts']}  {ev['agent']} {ev['action']} → {ev['target']}"))
    return 0


def cmd_provenance(args):
    """Filter the provenance event log for a holon."""
    from lib import kb as kbmod
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1
    events = kbmod.provenance(
        h.path,
        since=getattr(args, "since", None),
        evidence_path=getattr(args, "evidence", None),
        agent=getattr(args, "agent_filter", None),
        action=getattr(args, "action", None),
    )
    if args.json:
        out(events, as_json=True)
        return 0
    if not events:
        print(dim("No matching provenance events."))
        return 0
    for ev in events:
        line = f"  {ev['ts']}  {cyan(ev.get('agent','?'))}  {ev.get('action','?')}  → {ev.get('target','?')}"
        if ev.get("status"):
            line += f"  [{ev['status']}]"
        print(line)
        if ev.get("based_on"):
            for b in ev["based_on"]:
                print(f"      based_on: {dim(b)}")
    return 0


def cmd_kb_reconcile(args):
    """Reconcile two divergent KB files (e.g. from parallel agent forks)."""
    from lib import kb as kbmod
    with open(args.kb_a) as f:
        a = yaml.safe_load(f) or {}
    with open(args.kb_b) as f:
        b = yaml.safe_load(f) or {}
    merged = kbmod.reconcile(a, b)
    if args.output:
        with open(args.output, "w") as f:
            yaml.safe_dump(merged, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
        print(green(f"Wrote merged KB → {args.output}"))
    else:
        print(yaml.safe_dump(merged, sort_keys=False, default_flow_style=False))
    return 0



def cmd_migrate(args):
    """Migrate layout and schema: v3→v4 (dir layout) or v4→v5 (archetypal_mind schema)."""
    subcommand = getattr(args, "migration_target", "v3-to-v4")

    if subcommand == "v3-1":
        from lib.migration_v3_1 import run_migration_v3_1
        from lib.paths import universe_dir
        universe = universe_dir()
        dry = getattr(args, "dry_run", False)
        if dry:
            print(yellow("── DRY RUN — no files will be written ──"))
        print(f"Migrating _meta.yaml files to v3.1 edges schema under {universe}...")
        results = run_migration_v3_1(universe, dry_run=dry, skip_existing=True)
        if not results:
            print(green("No holons needed parent migration."))
            return 0
        migrated = sum(1 for logs in results.values() if any("OK" in l for l in logs))
        skipped = len(results) - migrated
        for path, logs in results.items():
            for line in logs:
                print(line)
        if dry:
            print(f"\nDry run: {migrated} holons would be updated, {skipped} skipped.")
        else:
            print(green(f"\nMigration v3.1 complete: {migrated} holons had edges.parent set."))
        return 0

    if subcommand == "v3-1-full":
        from lib.migration_v3_1 import run_migration_v3_1
        from lib.paths import universe_dir
        universe = universe_dir()
        dry = getattr(args, "dry_run", False)
        if dry:
            print(yellow("── DRY RUN — no files will be written ──"))
        print(f"Full v3.1 edges migration: relations → edges (children, semantic, subjects) under {universe}...")
        results = run_migration_v3_1(universe, dry_run=dry, skip_existing=False, full=True)
        if not results:
            print(green("No holons needed full edges migration."))
            return 0
        for path, logs in results.items():
            for line in logs:
                print(line)
        if dry:
            would_change = sum(1 for logs in results.values() if any("DRY" in l for l in logs))
            print(f"\nDry run: {would_change} holons would be modified, {len(results) - would_change} unchanged.")
        else:
            migrated = sum(1 for logs in results.values() if any("OK" in l for l in logs))
            print(green(f"\nMigration v3.1-full complete: {migrated} holons had edges fully populated."))
        return 0

    if subcommand == "v4-to-v5":
        from lib.migration_v5 import run_migration_v4_to_v5
        from lib.paths import universe_dir
        universe = universe_dir()
        dry = getattr(args, "dry_run", False)
        remove_old = getattr(args, "remove_old_blocks", False)

        if dry:
            print(yellow("── DRY RUN — no files will be written ──"))
        print(f"Migrating _meta.yaml files to v5 archetypal_mind schema under {universe}...")
        results = run_migration_v4_to_v5(universe, dry_run=dry, remove_old_blocks=remove_old)

        if not results:
            print(green("✅ No v4 flat blocks found — all holons already v5 or no specific holons."))
            return 0

        migrated = sum(1 for logs in results.values() if any("MIGRATE" in l for l in logs))
        skipped = len(results) - migrated
        for path, logs in results.items():
            for line in logs:
                print(line)

        if dry:
            print(f"\nDry run: {migrated} holons would be migrated, {skipped} skipped.")
            print("Run without --dry-run to apply.")
        else:
            print(green(f"\n✅ v4→v5 schema migration complete: {migrated} holons updated."))
            if remove_old:
                print("Old flat blocks removed.")
            else:
                print("Old flat blocks retained for read compatibility. Use --remove-old-blocks to strip them.")
        return 0

    # default: v3→v4 directory layout migration
    from lib.migration import run_migration_v3_to_v4
    from lib.paths import universe_dir
    repo = find_repo_root()
    universe = universe_dir()
    dry = getattr(args, "dry_run", False)

    if dry:
        print(yellow("── DRY RUN — no files will be moved ──"))

    print(f"Scanning {universe} for v3 quadrant routing dirs...")
    results = run_migration_v3_to_v4(universe, repo, dry_run=dry)

    if not results:
        print(green("✅ No v3 layout dirs found — tree is already v4 canonical."))
        return 0

    total_actions = 0
    for holon_rel, logs in results.items():
        print(f"\n{holon_rel}:")
        for line in logs:
            print(line)
        total_actions += len(logs)

    if dry:
        print(f"\nDry run complete: {len(results)} holons would be migrated ({total_actions} actions).")
        print("Run without --dry-run to apply.")
    else:
        print(green(f"\n✅ Migration complete: {len(results)} holons migrated ({total_actions} actions)."))
        print("Run 'holos refresh' to rebuild the search index and canonical paths.")
    return 0


def cmd_upgrade(args):
    """Re-apply current template to a holon (adds missing files/dirs, never overwrites)."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    fallback_tc = holon.type_code
    if not fallback_tc and holon.holon_id:
        parts = holon.holon_id.split(".")
        if len(parts) >= 3:
            fallback_tc = parts[2]
    sc_code = holon.scale_code
    if not sc_code and holon.holon_id:
        parts = holon.holon_id.split(".")
        if len(parts) >= 3:
            sc_code = parts[1]
    _, ops = sc.scaffold_holon(
        parent_path=holon.path.parent,
        slug=holon.path.name,
        name=holon.name,
        holon_type=holon.holon_type,
        scale_code=sc_code,
        type_code=fallback_tc,
        dry_run=True,
    )
    # Only apply ops for paths that don't exist
    missing = [(k, p, c) for k, p, c in ops if not p.exists()]
    if not missing:
        print(green(f"✅ {holon.holon_id} is up to date")); return

    if args.dry_run:
        _print_dry_run(missing, find_repo_root(), args.json); return

    sc._apply_ops(missing)
    dirs  = sum(1 for k,_,_ in missing if k=="dir")
    files = sum(1 for k,_,_ in missing if k=="file")
    print(green(f"✅ Upgraded {holon.holon_id}: +{dirs} dirs, +{files} files"))

# ─── upgrade-all ──────────────────────────────────────────────
def cmd_upgrade_all(args):
    total_dirs = total_files = 0
    for h in discover_holons():
        if h.meta.get("holon_class") == "module":
            continue
        tc = h.type_code
        if not tc and h.holon_id:
            parts = h.holon_id.split(".")
            if len(parts) >= 3:
                tc = parts[2]
        _, ops = sc.scaffold_holon(
            parent_path=h.path.parent, slug=h.path.name, name=h.name,
            holon_type=h.holon_type, scale_code=h.scale_code,
            type_code=tc, dry_run=True,
        )
        missing = [(k, p, c) for k, p, c in ops if not p.exists()]
        if missing and not args.dry_run:
            sc._apply_ops(missing)
        total_dirs  += sum(1 for k,_,_ in missing if k=="dir")
        total_files += sum(1 for k,_,_ in missing if k=="file")
    label = "Would add" if args.dry_run else "Added"
    print(green(f"✅ {label}: {total_dirs} dirs, {total_files} files across all holons"))

# ─── template commands ────────────────────────────────────────
def cmd_template_list(args):
    from lib.paths import templates_dir
    tdir = templates_dir()
    for f in sorted(tdir.rglob("*.j2")):
        print(f"  {f.relative_to(tdir)}")

def cmd_template_show(args):
    from lib.paths import templates_dir
    p = templates_dir() / args.name
    if not p.exists():
        print(red(f"❌ Not found: {args.name}")); return 1
    print(p.read_text())

def cmd_template_diff(args):
    """Show what upgrade would add to a holon."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    _, ops = sc.scaffold_holon(
        parent_path=holon.path.parent, slug=holon.path.name, name=holon.name,
        holon_type=holon.holon_type, scale_code=holon.scale_code,
        type_code=holon.type_code, dry_run=True,
    )
    missing = [(k, p, c) for k, p, c in ops if not p.exists()]
    if not missing:
        print(green("✅ No drift — holon matches current template")); return
    repo = find_repo_root()
    print(bold(f"Template drift for {holon.holon_id}: {len(missing)} missing items\n"))
    for k, p, _ in missing:
        sym = "📁" if k == "dir" else "📄"
        print(f"  {sym} {p.relative_to(repo)}")

# ─── import-content ───────────────────────────────────────────
def cmd_import_content(args):
    import shutil
    repo = find_repo_root()
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    source = Path(args.source).expanduser()
    if not source.exists():
        print(red(f"❌ Source not found: {source}")); return 1

    if args.into_evidence:
        dest = holon.path / "_Evidence" / args.into_evidence
    elif args.quadrant and args.aspect:
        dest = holon.path / args.quadrant / "_focal" / "_Aspects" / args.aspect
        if not (dest / "_OVERVIEW.md").exists():
            sc.add_aspect(holon.path, args.aspect, args.quadrant)
    elif args.quadrant:
        dest = holon.path / args.quadrant / "_focal"
    elif args.into_dir:
        dest = holon.path / args.into_dir
    else:
        print(red("❌ Specify --quadrant, --into-evidence, or --into-dir")); return 1

    dest.mkdir(parents=True, exist_ok=True)
    nf = nd = 0
    if source.is_file():
        shutil.copy2(source, dest / source.name); nf = 1
    else:
        for item in source.iterdir():
            t = dest / item.name
            if item.is_dir():
                if not t.exists(): shutil.copytree(item, t); nd += 1
            else:
                shutil.copy2(item, t); nf += 1
    print(green(f"✅ Imported → {dest.relative_to(repo)}"))
    print(dim(f"   {nf} files, {nd} dirs"))

# ─── port-theory ──────────────────────────────────────────────
def cmd_port_theory(args):
    import shutil
    repo = find_repo_root()
    source = Path(args.source).expanduser()
    if not source.exists():
        print(red(f"❌ Not found: {source}")); return 1
    dest = repo / "_THEORY" / args.into
    dest.mkdir(parents=True, exist_ok=True)
    if source.is_file():
        shutil.copy2(source, dest / source.name)
        print(green(f"✅ {source.name} → {dest.relative_to(repo)}"))
    else:
        for item in source.iterdir():
            t = dest / item.name
            if item.is_file(): shutil.copy2(item, t)
            elif not t.exists(): shutil.copytree(item, t)
        print(green(f"✅ Tree → {dest.relative_to(repo)}"))

# ─── taxonomy ─────────────────────────────────────────────────
def cmd_taxonomy(args):
    print(bold("\nScale Codes:"))
    for code, info in scale_codes().items():
        print(f"  {code}: {info['name']}  → {', '.join(info.get('examples',[])[:3])}")
    print(bold("\nType Codes:"))
    for code, info in type_codes().items():
        print(f"  {code}: {info['name']}  — {info.get('description','')}")
    print(bold("\nStage Codes:"))
    for code, info in stage_codes().items():
        print(f"  {code}: {info['name']}  (Tier: {info.get('tier','?')})")

# ─── lint ─────────────────────────────────────────────────────
def cmd_lint(args):
    from lib.validate import parse_frontmatter, validate_doc_frontmatter
    from lib.paths import vault_dir
    repo = find_repo_root()
    target = Path(args.path) if args.path else vault_dir()
    md_files = [target] if target.is_file() else list(target.rglob("*.md"))
    issues = []
    for md in md_files:
        if any(p.startswith(".") for p in md.parts): continue
        meta, _ = parse_frontmatter(md)
        if meta:
            rel = str(md.relative_to(repo))
            for sev, rule, msg in validate_doc_frontmatter(meta, rel):
                issues.append((rel, sev, f"{rule}: {msg}"))
    if not issues:
        print(green(f"✅ {len(md_files)} files linted, no issues")); return 0
    for path, sev, msg in issues:
        sym = {"error":"❌","warning":"⚠️ ","info":"ℹ️ "}.get(sev,"•")
        print(f"  {sym} {path}: {msg}")
    return 1 if any(s=="error" for _,s,_ in issues) else 0

# ─── ingest ───────────────────────────────────────────────────
def cmd_ingest(args):
    """Ingest a source file/URL into a holon's _Evidence/ and create an evidence pointer."""
    import shutil, urllib.request, urllib.parse
    repo = find_repo_root()
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    source = args.source
    ev_type = args.ev_type  # Primary, Secondary, Datasets, AI_Generated, Images
    ev_dir = holon.path / "_Evidence" / ev_type
    ev_dir.mkdir(parents=True, exist_ok=True)

    # Handle URL vs file
    is_url = source.startswith("http://") or source.startswith("https://")
    if is_url:
        fname = Path(urllib.parse.urlparse(source).path).name or "source.html"
        dest = ev_dir / fname
        if not args.dry_run:
            urllib.request.urlretrieve(source, dest)
    else:
        src_path = Path(source).expanduser()
        if not src_path.exists():
            print(red(f"❌ Source not found: {source}")); return 1
        dest = ev_dir / src_path.name
        if not args.dry_run:
            shutil.copy2(src_path, dest)

    # Create evidence pointer in aspect if specified
    pointer_path = None
    if args.quadrant and args.aspect:
        aspect_dir = holon.path / args.quadrant / "_focal" / "_Aspects" / args.aspect
        if not aspect_dir.exists():
            if not args.dry_run:
                sc.add_aspect(holon.path, args.aspect, args.quadrant)
        pointer_path = aspect_dir / "_evidence_pointers.md"
        pointer_entry = f"\n- [{dest.name}](../../../../../_Evidence/{ev_type}/{dest.name}) — {args.note or 'ingested'}\n"
        if not args.dry_run and pointer_path.exists():
            with open(pointer_path, "a") as f:
                f.write(pointer_entry)

    if args.dry_run:
        print(bold("[DRY RUN]"))
        print(f"  Would copy: {source}")
        print(f"  → {dest.relative_to(repo)}")
        if pointer_path:
            print(f"  → pointer in {pointer_path.relative_to(repo)}")
        return

    print(green(f"✅ Ingested → {dest.relative_to(repo)}"))
    if pointer_path:
        print(dim(f"   Pointer added to {pointer_path.relative_to(repo)}"))

# ─── ingest-batch ─────────────────────────────────────────────
def cmd_ingest_batch(args):
    """Ingest a directory of source files into a holon's _Evidence/ and create evidence pointers."""
    src_dir = Path(args.dir).expanduser()
    if not src_dir.is_dir():
        print(red(f"❌ Source directory not found: {args.dir}")); return 1

    import copy
    files = [f for f in src_dir.iterdir() if f.is_file() and not f.name.startswith(".")]
    if not files:
        print(yellow(f"No files found to ingest in {args.dir}"))
        return 0

    print(bold(f"Batch ingesting {len(files)} files from {src_dir}..."))
    successes = 0
    for f in files:
        file_args = copy.copy(args)
        file_args.source = str(f)
        try:
            cmd_ingest(file_args)
            successes += 1
        except Exception as e:
            print(red(f"❌ Failed to ingest {f.name}: {e}"))
    print(green(f"✅ Batch ingestion complete: {successes}/{len(files)} files successfully ingested"))
    return 0

# ─── validate-meta ────────────────────────────────────────────
def cmd_validate_meta(args):
    """Load any _meta.yaml and validate against the schema."""
    from lib.validate import validate_meta
    meta_path = Path(args.path).expanduser()
    if not meta_path.is_file():
        print(red(f"❌ File not found: {args.path}")); return 1

    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = yaml.safe_load(f)
    except Exception as e:
        print(red(f"❌ YAML parse error in {args.path}: {e}"))
        return 1

    if not meta:
        print(red(f"❌ Empty or invalid YAML: {args.path}"))
        return 1

    issues = validate_meta(meta, str(meta_path))
    if not issues:
        print(green(f"✅ {meta_path.name} is valid according to schema."))
        return 0
    else:
        print(red(f"❌ Validation errors in {meta_path.name}:"))
        for sev, rule, msg in issues:
            sym = {"error":"❌","warning":"⚠️ ","info":"ℹ️ "}.get(sev,"•")
            print(f"  {sym} [{rule}] {msg}")
        return 1

# ─── infer-state ─────────────────────────────────────────────
def cmd_infer_state(args):
    """Infer holon state (lesser/greater cycle) from _meta.yaml field heuristics."""
    from lib.infer_state import infer_holon_state, infer_all_holons

    if args.all:
        results = infer_all_holons(dry_run=args.dry_run)
        if args.json:
            out(results, as_json=True)
            return 0
        for hid, state in sorted(results.items()):
            print(f"\n{bold(hid)}:")
            for key, (old, new) in sorted(state.items()):
                dot = green("✅") if old != new else yellow("—")
                print(f"  {dot} {key}: {old} → {new}")
        total = sum(1 for s in results.values() if s)
        print(f"\n{green(f'{total} holons with inferred fields') if total else 'No changes needed'}")
        return 0

    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1
    state = infer_holon_state(holon, dry_run=args.dry_run)
    if args.json:
        out(state, as_json=True)
        return 0
    print(f"\n{bold(holon.name)} ({holon.holon_id}) state inference:")
    for key, (old, new) in sorted(state.items()):
        dot = green("✅") if old != new else yellow("—")
        print(f"  {dot} {key}: {old} → {new}")
    if state:
        print(f"\n  {green(f'{len(state)} field(s) inferred')}")
    if args.dry_run:
        print(f"  {yellow('Dry-run: no changes written')}")
    return 0


# ─── cache ──────────────────────────────────────────────────
def cmd_cache(args):
    """Manage the persistent holon tree cache (fast discovery)."""
    if args.status:
        cache = TreeCache()
        st = cache.stats()
        print(f"Status: {'stale' if st['stale'] else 'fresh'}")
        print(f"Cache path: {st.get('cache_path', '—')}")
        print(f"Holons: {st.get('holon_count', 0)}")
        print(f"File size: {st.get('file_size_bytes', 0)} bytes")
        return 0
    if args.clear:
        cache = TreeCache()
        cache.clear()
        print(green("✅ Cache cleared"))
        return 0
    cache = TreeCache()
    cache.rebuild()
    st = cache.stats()
    print(green(f"✅ Cache rebuilt ({st.get('holon_count', 0)} holons)"))


# ─── diff ─────────────────────────────────────────────────────
def cmd_diff(args):
    """Compare holon _meta.yaml across versions or cross-holon."""
    import subprocess
    import difflib
    from lib.paths import find_repo_root

    # ── Cross-holon comparison ─────────────────────────────────
    if args.cross:
        from lib.compare import compare_holons
        ids = args.cross if isinstance(args.cross, list) else args.cross.split()
        if len(ids) != 2:
            print(red("❌ --cross requires exactly two holon IDs (space-separated)")); return 1
        ha = find_holon_by_id(ids[0])
        hb = find_holon_by_id(ids[1])
        if not ha: print(red(f"❌ Not found: {ids[0]}")); return 1
        if not hb: print(red(f"❌ Not found: {ids[1]}")); return 1
        diff = compare_holons(ha, hb)
        if args.json:
            out({"field_diffs": diff.field_diffs, "structure_diffs": diff.structure_diffs, "stage_diffs": diff.stage_diffs}, as_json=True)
            return 0
        print(f"\n{bold('Cross-holon comparison')}: {cyan(ids[0])} vs {cyan(ids[1])}\n")
        if diff.field_diffs:
            print(bold("Field differences:"))
            for d in diff.field_diffs:
                print(f"  {d['path']}: populated in {yellow(d['populated_in'])}, undetermined in {yellow(d['undetermined_in'])}")
        if diff.structure_diffs:
            print(bold("Structural differences:"))
            for d in diff.structure_diffs:
                print(f"  block '{d['block']}': present in {cyan(d['present_in'])}, absent in {cyan(d['absent_in'])}")
        if diff.stage_diffs:
            print(bold("Stage differences:"))
            for d in diff.stage_diffs:
                print(f"  {d['path']}: {cyan(str(d.get('holon_value','')))} (baseline: {d.get('peer_population_pct','?')}% peers populated)")
        if not any([diff.field_diffs, diff.structure_diffs, diff.stage_diffs]):
            print(green("  No differences found"))
        return 0

    # ── Global gaps ────────────────────────────────────────────
    if args.global_gaps:
        from lib.compare import find_global_gaps
        gaps = find_global_gaps()
        if args.json:
            out(gaps, as_json=True)
            return 0
        if not gaps:
            print(green("\n✅ No global gaps found"))
            return 0
        print(bold(f"\nFields undetermined across ALL holons ({len(gaps)}):\n"))
        for path, holon_ids in sorted(gaps.items()):
            print(f"  {yellow(path)} ({len(holon_ids)} holons)")
        return 0

    # ── Stage baseline ─────────────────────────────────────────
    if args.baseline:
        holon = find_holon_by_id(args.holon_id)
        if not holon:
            print(red(f"❌ Not found: {args.holon_id}")); return 1
        from lib.compare import compare_to_stage_baseline
        diff = compare_to_stage_baseline(holon)
        if args.json:
            out({"stage_diffs": diff.stage_diffs, "field_diffs": diff.field_diffs, "structure_diffs": diff.structure_diffs}, as_json=True)
            return 0
        print(f"\n{bold(holon.name)} vs stage baseline ({holon.cog_stage}):\n")
        if diff.stage_diffs:
            for d in diff.stage_diffs:
                print(f"  {d['path']}: baseline {d.get('peer_population_pct','?')}% peers — holon has {yellow(str(d.get('holon_value','')))}")
        if not diff.field_diffs and not diff.structure_diffs and not diff.stage_diffs:
            print(green("  Holon matches its stage baseline"))
        return 0

    # ── vcs diff (original behavior) ───────────────────────────
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    meta_path = holon.path / "_meta.yaml"
    if not meta_path.is_file():
        print(red(f"❌ _meta.yaml not found for {args.holon_id}")); return 1

    repo_root = find_repo_root()
    rel_path = meta_path.relative_to(repo_root)

    git_cmd = ["git", "show", f"HEAD:{rel_path}"]
    res = subprocess.run(git_cmd, cwd=str(repo_root), capture_output=True, text=True)
    if res.returncode != 0:
        print(yellow(f"⚠️ Could not fetch git HEAD version of {rel_path}"))
        head_lines = []
    else:
        head_lines = res.stdout.splitlines(keepends=True)

    current_content = meta_path.read_text(encoding="utf-8")
    curr_lines = current_content.splitlines(keepends=True)

    diff_text = "".join(difflib.unified_diff(
        head_lines, curr_lines,
        fromfile=f"HEAD:{rel_path}",
        tofile=f"Current:{rel_path}"
    ))
    if not diff_text:
        print(green(f"✅ No differences found between current _meta.yaml and git HEAD for {args.holon_id}"))
        return 0

    print(bold(f"\nDifferences for {args.holon_id} _meta.yaml:\n"))
    for line in diff_text.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            print(green(line))
        elif line.startswith("-") and not line.startswith("---"):
            print(red(line))
        elif line.startswith("@@"):
            print(cyan(line))
        else:
            print(line)
    print()
    return 0


# ─── cascade ─────────────────────────────────────────────────
def cmd_cascade(args):
    """Cascade operations: reparent, delete, propagate."""
    from lib.cascade import cascade_reparent, cascade_delete, cascade_propagate_state

    if args.cascade_cmd == "reparent":
        result = cascade_reparent(args.holon_id, args.new_parent, dry_run=args.dry_run)
        if args.json:
            out(result, as_json=True); return 0
        print(bold(f"\nReparent {args.holon_id} → {args.new_parent}:\n"))
        for key, val in result.items():
            if isinstance(val, list):
                print(f"  {key}: {', '.join(val)}")
            else:
                print(f"  {key}: {val}")
        if args.dry_run:
            print(yellow("\n  Dry-run: no changes written"))
        return 0

    if args.cascade_cmd == "delete":
        result = cascade_delete(args.holon_id, dry_run=args.dry_run)
        if args.json:
            out(result, as_json=True); return 0
        print(bold(f"\nDelete {args.holon_id}:\n"))
        for key, val in result.items():
            if isinstance(val, list):
                print(f"  {key}: {', '.join(val)}")
            else:
                print(f"  {key}: {val}")
        if args.dry_run:
            print(yellow("\n  Dry-run: no changes written"))
        return 0

    if args.cascade_cmd == "propagate":
        result = cascade_propagate_state(args.holon_id, args.field, args.value, dry_run=args.dry_run)
        if args.json:
            out(result, as_json=True); return 0
        print(bold(f"\nPropagate {args.field}={args.value} from {args.holon_id}:\n"))
        for key, val in result.items():
            if isinstance(val, list):
                print(f"  {key}: {', '.join(val)}")
            else:
                print(f"  {key}: {val}")
        if args.dry_run:
            print(yellow("\n  Dry-run: no changes written"))
        return 0


# ─── check-structural ────────────────────────────────────────
def cmd_check_structural(args):
    """Run cross-holon structural validation checks."""
    from lib.validate import run_structural_validation, ValidationIssue

    issues = run_structural_validation()

    if args.json:
        out([{"severity": i.severity, "path": i.path, "rule": i.rule, "message": i.message}
             for i in issues], as_json=True)
        return 0

    if not issues:
        print(green("✅ No structural issues found"))
        return 0

    errors = [i for i in issues if i.severity == "error"]
    warnings = [i for i in issues if i.severity == "warning"]

    if errors:
        print(bold(f"\nErrors ({len(errors)}):"))
        for i in errors:
            print(f"  ❌ [{i.rule}] {i.path}: {i.message}")
    if warnings:
        print(bold(f"\nWarnings ({len(warnings)}):"))
        for i in warnings:
            print(f"  ⚠️  [{i.rule}] {i.path}: {i.message}")
    infos = [i for i in issues if i.severity not in ("error", "warning")]
    if infos:
        print(bold(f"\nInfo ({len(infos)}):"))
        for i in infos:
            print(f"  ℹ️  [{i.rule}] {i.path}: {i.message}")

    print(f"\n{'❌ FAIL' if errors else '⚠️  WARNINGS'} — {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0

# ─── theater-link ─────────────────────────────────────────────
def cmd_theater_link(args):
    """Create a theater manifestation holon under a parent, linked to a canonical theater."""
    from lib.holon import write_meta
    repo = find_repo_root()

    canonical = find_holon_by_id(args.canonical_id)
    if not canonical:
        print(red(f"❌ Canonical theater not found: {args.canonical_id}")); return 1
    if canonical.holon_type not in ("theater", "crisis"):
        print(red(f"❌ {args.canonical_id} is not a theater/crisis holon")); return 1

    parent = find_holon_by_id(args.parent_id)
    if not parent:
        print(red(f"❌ Parent not found: {args.parent_id}")); return 1

    placement = get_placement(canonical.holon_type)
    if not placement.get("has_theaters", False):
        # Check parent has_theaters
        parent_placement = get_placement(parent.holon_type)
        if not parent_placement.get("has_theaters", False):
            print(red(f"❌ Parent type '{parent.holon_type}' does not support _Theaters/")); return 1

    slug = args.slug or f"{canonical.slug}-{parent.slug}"
    theater_dir = parent.path / "_Theaters"
    theater_dir.mkdir(exist_ok=True)

    holon_path, ops = sc.scaffold_holon(
        parent_path=theater_dir,
        slug=slug,
        name=args.name or f"{canonical.name} — {parent.name}",
        holon_type=canonical.holon_type,
        scale_code=canonical.scale_code,
        type_code=canonical.type_code,
        extra_meta={
            "relations": {
                "manifestation": {
                    "is_manifestation_of": canonical.holon_id,
                    "pattern_strength": "medium",
                }
            }
        },
        dry_run=args.dry_run,
    )

    if args.dry_run:
        _print_dry_run(ops, repo, args.json); return

    print(green(f"✅ Theater manifestation created: {holon_path.relative_to(repo)}"))
    print(dim(f"   is_manifestation_of: {canonical.holon_id}"))

# ─── synthesize ───────────────────────────────────────────────
# ─── synthesize ───────────────────────────────────────────────
def cmd_synthesize(args):
    """
    Generate a synthesis prompt file for AI agent execution.
    Supports intra-holon layers (stage/aspect/quadrant/holon/root)
    and inter-holon types (compare/aggregate/theater/stage-slice).
    """
    from lib import synthesis as syn
    repo = find_repo_root()
    templates_dir = repo / "_INSTRUMENTS" / "templates" / "synthesis"

    INTRA_LAYERS = {"stage", "aspect", "quadrant", "holon", "root",
                    "catalyst", "shadow", "drives", "great-way", "transformation", "polarity",
                    "unified-understanding",
                    "cross-domain", "state-transition", "archetypal-coherence"}
    INTER_TYPES  = {"compare", "aggregate", "theater", "stage-slice"}
    layer = args.layer

    # ── Resolve template ──
    template_map = {
        "stage":          "01_stage_analysis.md",
        "aspect":         "02_aspect_synthesis.md",
        "quadrant":       "03_quadrant_synthesis.md",
        "holon":          "04_holon_synthesis.md",
        "root":           "05_root_profile.md",
        "compare":        "06_compare.md",
        "aggregate":      "07_aggregate.md",
        "theater":        "08_theater.md",
        "stage-slice":    "09_stage_slice.md",
        "catalyst":       "10_catalyst_processing.md",
        "shadow":         "11_shadow_synthesis.md",
        "drives":         "12_drives_synthesis.md",
        "great-way":      "13_great_way.md",
        "transformation": "14_transformation.md",
        "polarity":       "15_polarity.md",
        "unified-understanding": "16_unified_understanding.md",
        "cross-domain":        "17_cross_domain.md",
        "state-transition":    "18_state_transition.md",
        "archetypal-coherence": "19_archetypal_coherence.md",
    }
    template_path = templates_dir / template_map[layer]
    if not template_path.exists():
        print(red(f"❌ Template not found: {template_path.name}"))
        print(yellow(f"   Run: holos synthesize --layer {layer} (template missing — create it first)"))
        return 1
    template = template_path.read_text(encoding="utf-8")

    # ── INTRA-HOLON layers ──
    if layer in INTRA_LAYERS:
        holon = find_holon_by_id(args.holon_id)
        if not holon:
            print(red(f"❌ Not found: {args.holon_id}")); return 1

        # Readiness check
        readiness = syn.compute_readiness(holon)
        layer_ready = readiness["layers"].get(layer, {}).get("ready", True)
        if not layer_ready and not args.force:
            _print_readiness_warning(readiness, layer)
            if not args.yes:
                print(yellow("\n   Proceed anyway? Use --force to skip this check."))
                return

        # Collect context
        try:
            ctx = syn.collect_content(holon, layer,
                                      quadrant=getattr(args, "quadrant", None),
                                      aspect=getattr(args, "aspect", None),
                                      stage=getattr(args, "stage", None))
        except ValueError as e:
            print(red(f"❌ {e}"))
            return 1

        # Resolve output paths
        output_paths = syn.resolve_output_paths(
            holon, layer,
            quadrant=getattr(args, "quadrant", None),
            aspect=getattr(args, "aspect", None),
            stage=getattr(args, "stage", None),
        )

        # Prompt file location
        prompt_dir = holon.path / "_Synthesis" / "_synthesis_prompts"
        fname_parts = [layer]
        if getattr(args, "quadrant", None): fname_parts.append(args.quadrant)
        if getattr(args, "aspect", None):   fname_parts.append(args.aspect)
        if getattr(args, "stage", None):    fname_parts.append(args.stage)
        prompt_file = prompt_dir / f"{'_'.join(fname_parts)}.prompt.md"
        holon_for_tracking = holon

    # ── INTER-HOLON types ──
    elif layer == "compare":
        if not args.holon_id or not args.compare_with:
            print(red("❌ --holon-id and --compare-with required for compare")); return 1
        h1 = find_holon_by_id(args.holon_id)
        h2 = find_holon_by_id(args.compare_with)
        if not h1: print(red(f"❌ Not found: {args.holon_id}")); return 1
        if not h2: print(red(f"❌ Not found: {args.compare_with}")); return 1
        ctx = syn.collect_compare_content(h1, h2,
                                          quadrant=getattr(args, "quadrant", None),
                                          aspect=getattr(args, "aspect", None))
        output_paths = syn.resolve_output_paths(h1, "compare",
                                                aspect=h2.slug,
                                                quadrant=getattr(args, "quadrant", None))
        prompt_dir = h1.path / "_Synthesis" / "_synthesis_prompts"
        prompt_file = prompt_dir / f"compare_{h2.slug}_{getattr(args,'quadrant','all')}.prompt.md"
        holon_for_tracking = h1

    elif layer == "aggregate":
        holon = find_holon_by_id(args.holon_id)
        if not holon: print(red(f"❌ Not found: {args.holon_id}")); return 1
        if holon.meta.get("holon_class") == "general":
            q = "general"
        else:
            q = getattr(args, "quadrant", None) or "LR"
        ctx = syn.collect_aggregate_content(holon, q)
        output_paths = syn.resolve_output_paths(holon, "aggregate", quadrant=q)
        prompt_dir = holon.path / "_Synthesis" / "_synthesis_prompts"
        prompt_file = prompt_dir / f"aggregate_{q}.prompt.md"
        holon_for_tracking = holon

    elif layer == "theater":
        canonical = find_holon_by_id(args.holon_id)
        if not canonical: print(red(f"❌ Not found: {args.holon_id}")); return 1
        ctx = syn.collect_theater_content(canonical)
        output_paths = syn.resolve_output_paths(canonical, "theater")
        prompt_dir = canonical.path / "_Synthesis" / "_synthesis_prompts"
        prompt_file = prompt_dir / "theater_synthesis.prompt.md"
        holon_for_tracking = canonical

    elif layer == "stage-slice":
        if not args.stage or not args.holon_type:
            print(red("❌ --stage and --holon-type required for stage-slice")); return 1
        ctx = syn.collect_stage_slice_content(args.stage, args.holon_type)
        research_dir = repo / "_RESEARCH" / "stage_slices"
        research_dir.mkdir(parents=True, exist_ok=True)
        prompt_dir = research_dir
        prompt_file = research_dir / f"{args.stage}_{args.holon_type}.prompt.md"
        output_paths = [{"path": str(research_dir / f"{args.stage}_{args.holon_type}_synthesis.md"),
                         "description": f"Stage-slice synthesis: {args.stage} across all {args.holon_type} holons"}]
        holon_for_tracking = None

    # ── Build output targets section ──
    output_section = "\n## Output Targets\n\n"
    output_section += "Write the following files (overwrite if exists, create parent dirs if needed):\n\n"
    for op in output_paths:
        output_section += f"- **`{op['path']}`** — {op['description']}\n"
    output_section += "\nEach file must begin with this frontmatter:\n"
    output_section += f"```yaml\n---\nsynthesis_status: ai-draft\ngenerated_by: {template_map[layer]}\ngenerated_at: [current ISO timestamp]\nholon_id: {ctx.get('holon_id', ctx.get('holon1_id', 'unknown'))}\n---\n```\n"

    # ── Render prompt ──
    prompt = template
    for k, v in ctx.items():
        prompt = prompt.replace(f"{{{k}}}", str(v))
    prompt += output_section

    if args.dry_run:
        print(bold(f"[DRY RUN] Would write: {prompt_file}"))
        print(dim(f"Template: {template_path.name}"))
        print(dim(f"Context keys: {list(ctx.keys())}"))
        print(dim(f"Output targets: {len(output_paths)}"))
        for op in output_paths:
            print(dim(f"  → {op['path']}"))
        return

    # ── Write prompt file ──
    prompt_dir.mkdir(parents=True, exist_ok=True)
    prompt_file.write_text(prompt, encoding="utf-8")

    # ── Track synthesis state ──
    if holon_for_tracking:
        syn.update_synthesis_state(holon_for_tracking, layer)

    print(green(f"✅ Synthesis prompt ready"))
    print(f"   {prompt_file.relative_to(repo)}")
    print(dim(f"   Layer: {layer}  |  Template: {template_path.name}"))
    print(dim(f"   Output targets: {len(output_paths)}"))
    for op in output_paths:
        print(dim(f"   → {op['path']}"))

    if args.json:
        out({"prompt_file": str(prompt_file.relative_to(repo)),
             "layer": layer,
             "output_targets": output_paths,
             "context_keys": list(ctx.keys())}, as_json=True)


def _print_readiness_warning(readiness: dict, layer: str) -> None:
    """Print a readiness warning before synthesis."""
    layer_data = readiness["layers"].get(layer, {})
    print(yellow(f"\n⚠️  Low readiness for {layer} synthesis on {readiness['name']}"))
    if layer == "stage":
        pct = readiness["layers"]["stage"]["pct"]
        print(yellow(f"   Stage files populated: {pct}%"))
    elif layer == "aspect":
        pct = readiness["layers"]["aspect"]["pct"]
        print(yellow(f"   Aspects synthesized: {pct}%"))
    elif layer == "quadrant":
        pct = readiness["layers"]["aspect"]["pct"]
        print(yellow(f"   Aspect overviews available: {pct}% (quadrant synthesis needs aspect overviews)"))
    elif layer == "holon":
        q_pct = readiness["layers"]["quadrant"]["pct"]
        print(yellow(f"   Dimensions synthesized: {q_pct}% (holon synthesis needs both dimensions)"))
    elif layer == "root":
        ic = readiness["layers"]["holon"]["integral_coherence"]
        print(yellow(f"   Integral coherence: {'✅' if ic else '❌ not synthesized'}"))
    elif layer == "catalyst":
        cat = readiness["layers"]["catalyst"]
        print(yellow(f"   Contact Boundary overview: {'✅' if cat['contact_boundary'] else '❌ not synthesized'}"))
        print(yellow(f"   Ingestion Patterns overview: {'✅' if cat['ingestion_patterns'] else '❌ not synthesized'}"))
    elif layer == "shadow":
        sh = readiness["layers"]["shadow"]
        print(yellow(f"   Catalyst Processing: {'✅' if sh['catalyst_processing_populated'] else '❌ not synthesized'}"))
        print(yellow(f"   Submergent Knot Inventory: {'✅' if sh['submergent_knot_inventory'] else '❌ not synthesized'}"))
        print(yellow(f"   Emergent Unconscious Horizon: {'✅' if sh['emergent_unconscious_horizon'] else '❌ not synthesized'}"))
        print(yellow(f"   Embedded Unconscious Map: {'✅' if sh['embedded_unconscious_map'] else '❌ not synthesized'}"))
    elif layer == "drives":
        dr = readiness["layers"]["drives"]
        print(yellow(f"   Shadow Analysis: {'✅' if dr['shadow_analysis_populated'] else '❌ not synthesized'}"))
        print(yellow(f"   Drive Architecture overview: {'✅' if dr['drive_architecture'] else '❌ not synthesized'}"))
    elif layer == "great-way":
        gw = readiness["layers"]["great-way"]
        print(yellow(f"   Drives Integration: {'✅' if gw['drives_integration_populated'] else '❌ not synthesized'}"))
        print(yellow(f"   Parent LL/LR ready: {'✅' if gw['parent_ready'] else '❌ not ready'} ({gw['parent_details']})"))
    elif layer == "transformation":
        tr = readiness["layers"]["transformation"]
        print(yellow(f"   Great Way: {'✅' if tr['great_way_populated'] else '❌ not synthesized'}"))
        print(yellow(f"   Transformation Readiness overview: {'✅' if tr['transformation_readiness'] else '❌ not synthesized'}"))
    elif layer == "polarity":
        pol = readiness["layers"]["polarity"]
        print(yellow(f"   Transformation Events: {'✅' if pol['transformation_events_populated'] else '❌ not synthesized'}"))
    print(yellow(f"   Overall readiness: {readiness['overall_pct']}% ({readiness['overall']})"))


# ─── readiness ────────────────────────────────────────────────
def cmd_readiness(args):
    """Research dashboard: show synthesis readiness for a holon or all holons."""
    from lib import synthesis as syn

    if args.holon_id:
        holon = find_holon_by_id(args.holon_id)
        if not holon:
            print(red(f"❌ Not found: {args.holon_id}")); return 1
        r = syn.compute_readiness(holon)
        if args.json:
            out(r, as_json=True); return
        _print_readiness_report(r, verbose=True)
    else:
        # All holons summary
        holons = list(discover_holons())
        if args.json:
            results = [syn.compute_readiness(h) for h in holons]
            out(results, as_json=True); return

        print(bold(f"\nSynthesis Readiness — {len(holons)} holons\n"))
        print(f"  {'Holon ID':40s} {'Overall':10s} {'Stg%':4s} {'Asp%':4s} {'Q%':3s} {'IC':2s} {'Pr':2s} {'Ct':2s} {'Sh':2s} {'Dr':2s} {'GW':2s} {'Tr':2s} {'Po':2s}")
        print(f"  {'-'*40} {'-'*10} {'-'*4} {'-'*4} {'-'*3} {'-'*2} {'-'*2} {'-'*2} {'-'*2} {'-'*2} {'-'*2} {'-'*2} {'-'*2}")

        for h in sorted(holons, key=lambda x: x.holon_id):
            r = syn.compute_readiness(h)
            layers = r["layers"]
            ic = "✅" if layers["holon"]["integral_coherence"] else "❌"
            prof = "✅" if layers["root"]["profile_synthesized"] else "❌"
            cat = "✅" if layers["catalyst"]["ready"] else "❌"
            sha = "✅" if layers["shadow"]["ready"] else "❌"
            dri = "✅" if layers["drives"]["ready"] else "❌"
            gw = "✅" if layers["great-way"]["ready"] else "❌"
            tr = "✅" if layers["transformation"]["ready"] else "❌"
            pol = "✅" if layers["polarity"]["ready"] else "❌"
            overall_color = green if r["overall_pct"] > 50 else (yellow if r["overall_pct"] > 0 else red)
            
            print(f"  {cyan(h.holon_id):49s} "
                  f"{overall_color(r['overall']):19s} "
                  f"{layers['stage']['pct']:3d}% "
                  f"{layers['aspect']['pct']:3d}% "
                  f"{layers['quadrant']['pct']:2d}%  "
                  f"{ic:2s} {prof:2s} {cat:2s} {sha:2s} {dri:2s} {gw:2s} {tr:2s} {pol:2s}")


def _print_readiness_report(r: dict, verbose: bool = False) -> None:
    """Print detailed readiness report for one holon."""
    from lib import synthesis as syn
    layers = r["layers"]
    overall_color = green if r["overall_pct"] > 50 else (yellow if r["overall_pct"] > 0 else red)

    print(bold(f"\n{r['name']} ({r['holon_id']})"))
    print(f"  Overall: {overall_color(r['overall'])} ({r['overall_pct']}%)\n")

    print(f"  {'Layer':15s} {'Status':12s} {'Coverage / Requirements'}")
    print(f"  {'-'*15} {'-'*12} {'-'*55}")

    # Stage layer
    sl = layers["stage"]
    stage_color = green if sl["pct"] > 50 else (yellow if sl["pct"] > 0 else red)
    stage_pct = f"{sl['pct']}%"
    print(f"  {'stage':15s} {stage_color(stage_pct):21s} {sl['populated']}/{sl['total']} stage files populated")

    # Aspect layer
    al = layers["aspect"]
    aspect_color = green if al["pct"] > 50 else (yellow if al["pct"] > 0 else red)
    aspect_pct = f"{al['pct']}%"
    print(f"  {'aspect':15s} {aspect_color(aspect_pct):21s} {al['synthesized']}/{al['total']} aspect overviews written")

    # Quadrant layer
    ql = layers["quadrant"]
    q_color = green if ql["pct"] > 50 else (yellow if ql["pct"] > 0 else red)
    q_pct = f"{ql['pct']}%"
    print(f"  {'quadrant':15s} {q_color(q_pct):21s} {ql['synthesized']}/{ql['total']} dimension overviews written")

    # Holon layer
    hl = layers["holon"]
    h_status = "✅ done" if hl["integral_coherence"] else "❌ pending"
    print(f"  {'holon':15s} {h_status:12s} integral coherence + shadow analysis")

    # Root layer
    rl = layers["root"]
    r_status = "✅ done" if rl["profile_synthesized"] else "❌ pending"
    print(f"  {'root':15s} {r_status:12s} _PROFILE.md + _NARRATIVE.md")

    # Catalyst layer
    cat = layers["catalyst"]
    cat_status = "✅ done" if cat["ready"] else "❌ pending"
    print(f"  {'catalyst':15s} {cat_status:12s} contact boundary ({'✅' if cat['contact_boundary'] else '❌'}) + ingestion patterns ({'✅' if cat['ingestion_patterns'] else '❌'})")

    # Shadow layer
    sh = layers["shadow"]
    sh_status = "✅ done" if sh["ready"] else "❌ pending"
    print(f"  {'shadow':15s} {sh_status:12s} catalyst processing ({'✅' if sh['catalyst_processing_populated'] else '❌'}) + shadow aspects ({'✅' if sh['submergent_knot_inventory'] and sh['emergent_unconscious_horizon'] and sh['embedded_unconscious_map'] else '❌'})")

    # Drives layer
    dr = layers["drives"]
    dr_status = "✅ done" if dr["ready"] else "❌ pending"
    print(f"  {'drives':15s} {dr_status:12s} shadow analysis ({'✅' if dr['shadow_analysis_populated'] else '❌'}) + drive architecture ({'✅' if dr['drive_architecture'] else '❌'})")

    # Great-Way layer
    gw = layers["great-way"]
    gw_status = "✅ done" if gw["ready"] else "❌ pending"
    print(f"  {'great-way':15s} {gw_status:12s} drives integration ({'✅' if gw['drives_integration_populated'] else '❌'}) + parent overviews ({'✅' if gw['parent_ready'] else '❌'})")

    # Transformation layer
    tr = layers["transformation"]
    tr_status = "✅ done" if tr["ready"] else "❌ pending"
    print(f"  {'transformation':15s} {tr_status:12s} great way ({'✅' if tr['great_way_populated'] else '❌'}) + transformation readiness ({'✅' if tr['transformation_readiness'] else '❌'})")

    # Polarity layer
    pol = layers["polarity"]
    pol_status = "✅ done" if pol["ready"] else "❌ pending"
    print(f"  {'polarity':15s} {pol_status:12s} transformation events ({'✅' if pol['transformation_events_populated'] else '❌'})")

    if verbose:
        # Per-quadrant breakdown
        print(f"\n  Quadrant breakdown:")
        for q, qd in ql["by_quadrant"].items():
            sym = "✅" if qd["has_overview"] else "❌"
            print(f"    {sym} {q}: {'synthesized' if qd['has_overview'] else 'stub'} (density: {qd['density']} lines)")

        # Next recommended action
        print(f"\n  Next action:")
        if sl["pct"] == 0:
            print(yellow(f"    → Ingest evidence, then: holos synthesize --holon-id {r['holon_id']} --layer stage --quadrant LR --aspect Governance --stage L4"))
        elif al["pct"] == 0:
            first_aspect = next(iter(al["by_aspect"]), None)
            if first_aspect:
                q, a = first_aspect.split("/")
                print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer aspect --quadrant {q} --aspect {a}"))
        elif ql["pct"] < 100:
            missing_q = [q for q, qd in ql["by_quadrant"].items() if not qd["has_overview"]]
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer quadrant --quadrant {missing_q[0]}"))
        elif not hl["integral_coherence"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer holon"))
        elif not rl["profile_synthesized"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer root"))
        elif not cat["ready"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer catalyst"))
        elif not sh["ready"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer shadow"))
        elif not dr["ready"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer drives"))
        elif not gw["ready"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer great-way"))
        elif not tr["ready"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer transformation"))
        elif not pol["ready"]:
            print(yellow(f"    → holos synthesize --holon-id {r['holon_id']} --layer polarity"))
        else:
            print(green(f"    → All layers synthesized! Run: holos check"))

    # Synthesis state from meta
    holon = find_holon_by_id(r["holon_id"])
    if holon:
        from lib import synthesis as syn
        state = syn.get_synthesis_state(holon)
        last = state.get("last_synthesized", {})
        if last:
            print(f"\n  Last synthesized:")
            for layer, ts in last.items():
                print(f"    {layer}: {ts}")

# ─── dry-run helper ───────────────────────────────────────────
def _print_dry_run(ops, repo, as_json=False):
    if as_json:
        out([{"kind": k, "path": str(p.relative_to(repo))} for k,p,_ in ops], as_json=True)
        return
    print(bold(f"\n[DRY RUN] {len(ops)} operations:\n"))
    for kind, path, _ in ops[:60]:
        sym = "📁" if kind == "dir" else "📄"
        print(f"  {sym} {path.relative_to(repo)}")
    if len(ops) > 60:
        print(dim(f"  ... and {len(ops)-60} more"))

# ─── Main ─────────────────────────────────────────────────────

# ─── agenda ───────────────────────────────────────────────────
def cmd_agenda(args):
    """Prioritized research agenda for a holon based on readiness gaps."""
    from lib import synthesis as syn
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    if getattr(args, "branch", False):
        descendants = [h for h in discover_holons() if h.path.is_relative_to(holon.path)]
        all_items = []
        for h in descendants:
            r_h = syn.compute_readiness(h)
            all_items.extend(_build_agenda(h, r_h))
        order = {"HIGH": 0, "MED": 1, "LOW": 2}
        all_items.sort(key=lambda x: order.get(x["priority"], 3))
        agenda = all_items[:30]

        if args.json:
            out(agenda, as_json=True); return

        print(bold(f"\nResearch Agenda (Branch) — {holon.name} ({holon.holon_id})\n"))
        for i, item in enumerate(agenda, 1):
            priority_color = red if item["priority"] == "HIGH" else (yellow if item["priority"] == "MED" else dim)
            print(f"  {i:2d}. [{priority_color(item['priority'])}] {item['action']}")
            print(dim(f"       {item['rationale']}"))
            print()
        return

    r = syn.compute_readiness(holon)
    layers = r["layers"]

    if args.json:
        agenda = _build_agenda(holon, r)
        out(agenda, as_json=True); return

    print(bold(f"\nResearch Agenda — {holon.name} ({holon.holon_id})\n"))
    print(f"  Overall readiness: {r['overall']} ({r['overall_pct']}%)\n")

    agenda = _build_agenda(holon, r)
    for i, item in enumerate(agenda, 1):
        priority_color = red if item["priority"] == "HIGH" else (yellow if item["priority"] == "MED" else dim)
        print(f"  {i:2d}. [{priority_color(item['priority'])}] {item['action']}")
        print(dim(f"       {item['rationale']}"))
        print()


def _build_agenda(holon, readiness: dict) -> list:
    """Build prioritized research agenda from readiness gaps."""
    items = []
    layers = readiness["layers"]
    hid = holon.holon_id

    # Priority 1: UL shadow aspects with zero content (most neglected)
    from lib.taxonomy import load_taxonomy
    from lib.synthesis import is_stub
    tax = load_taxonomy()
    shadow_aspects = {
        "Significator_Configuration", "Submergent_Knot_Inventory", "Emergent_Unconscious_Horizon",
        "Atman_Project_Signature", "Jonah_Complex_Expression", "Dark_Addiction_Map",
        "Dark_Allergy_Map", "Golden_Addiction_Map", "Golden_Allergy_Map",
        "Contact_Boundary_Configuration", "Polarity_Crystallization_Status",
        "Matrix_Potentiator_Integration",
    }
    ll_priority_aspects = {
        "Projection_Ecology", "vMeme_Conflict_Map", "Trauma_Substrate",
        "Contact_Boundary_Dynamics", "Intersubjective_Contact_Quality",
    }

    for q in QUADRANT_NAMES:
        aspects_path = holon.path / q / "_focal" / "_Aspects"
        if not aspects_path.exists():
            continue
        for aspect_dir in sorted(aspects_path.iterdir()):
            if not aspect_dir.is_dir() or aspect_dir.name.startswith("_"):
                continue
            ov = aspect_dir / "_OVERVIEW.md"
            if is_stub(ov):
                is_shadow = aspect_dir.name in shadow_aspects
                is_ll_priority = aspect_dir.name in ll_priority_aspects
                priority = "HIGH" if (is_shadow or is_ll_priority) else "MED"
                items.append({
                    "priority": priority,
                    "action": f"holos synthesize --holon-id {hid} --layer aspect --quadrant {q} --aspect {aspect_dir.name}",
                    "rationale": f"{q}/{aspect_dir.name} — {'shadow architecture (interior-first priority)' if is_shadow else 'intersubjective field (LL priority)' if is_ll_priority else 'aspect overview missing'}",
                })

    # Priority 2: missing quadrant overviews
    for q, qd in layers["quadrant"]["by_quadrant"].items():
        if not qd["has_overview"]:
            items.append({
                "priority": "MED",
                "action": f"holos synthesize --holon-id {hid} --layer quadrant --quadrant {q}",
                "rationale": f"{q} quadrant overview not yet synthesized",
            })

    # Priority 3: holon-level synthesis
    if not layers["holon"]["integral_coherence"]:
        items.append({
            "priority": "MED" if layers["quadrant"]["pct"] > 50 else "LOW",
            "action": f"holos synthesize --holon-id {hid} --layer holon",
            "rationale": "Integral coherence + shadow analysis not yet synthesized",
        })

    # Priority 3.5: v3.0 Dynamics Pipeline layers
    if not layers["catalyst"]["ready"]:
        items.append({
            "priority": "HIGH" if layers["quadrant"]["pct"] > 50 else "MED",
            "action": f"holos synthesize --holon-id {hid} --layer catalyst",
            "rationale": "Catalyst processing analysis pending (requires Contact_Boundary_Configuration and Catalyst_Ingestion_Patterns)",
        })
    elif not layers["shadow"]["ready"]:
        items.append({
            "priority": "HIGH",
            "action": f"holos synthesize --holon-id {hid} --layer shadow",
            "rationale": "Shadow analysis pending (requires Catalyst Processing and UL shadow aspects)",
        })
    elif not layers["drives"]["ready"]:
        items.append({
            "priority": "HIGH",
            "action": f"holos synthesize --holon-id {hid} --layer drives",
            "rationale": "Drives integration analysis pending (requires Shadow Analysis and Drive_Architecture overview)",
        })
    elif not layers["great-way"]["ready"]:
        items.append({
            "priority": "MED",
            "action": f"holos synthesize --holon-id {hid} --layer great-way",
            "rationale": "Great Way container analysis pending (requires Drives Integration and Parent LL/LR overviews)",
        })
    elif not layers["transformation"]["ready"]:
        items.append({
            "priority": "MED",
            "action": f"holos synthesize --holon-id {hid} --layer transformation",
            "rationale": "Transformation/frame-change analysis pending (requires Great Way and UL Transformation_Readiness)",
        })
    elif not layers["polarity"]["ready"]:
        items.append({
            "priority": "MED",
            "action": f"holos synthesize --holon-id {hid} --layer polarity",
            "rationale": "Polarity branch aggregation pending (requires Transformation Events)",
        })

    # Priority 4: evidence ingestion (if stage layer is empty)
    if layers["stage"]["pct"] == 0:
        items.insert(0, {
            "priority": "HIGH",
            "action": f"holos ingest <file> --holon-id {hid} --quadrant UL --aspect Significator_Configuration",
            "rationale": "No evidence ingested yet — start with UL/Significator_Configuration",
        })

    # Sort: HIGH first, then MED, then LOW
    order = {"HIGH": 0, "MED": 1, "LOW": 2}
    items.sort(key=lambda x: order.get(x["priority"], 3))
    return items[:20]  # top 20


# ─── brief ────────────────────────────────────────────────────
def cmd_brief(args):
    """Export a research brief from a holon's synthesis chain."""
    from lib.synthesis import is_stub
    from lib.timeline import read_timeline
    repo = find_repo_root()
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}")); return 1

    hp = holon.path
    sections = []

    # Header
    sections.append(f"# Research Brief: {holon.name}\n")
    sections.append(f"**Holon ID**: {holon.holon_id}  \n**Type**: {holon.holon_type}  \n**Generated**: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    # Stage CoG from meta
    cog = holon.meta.get("stage", {}).get("center_of_gravity", [])
    if cog:
        sections.append(f"**Stage CoG**: {', '.join(cog)}\n")

    # Profile
    profile = hp / "_PROFILE.md"
    if not is_stub(profile):
        sections.append(f"\n---\n\n{profile.read_text(encoding='utf-8')}")

    # Quadrant overviews
    for q in QUADRANT_NAMES:
        ov = hp / q / "_focal" / "_OVERVIEW.md"
        if not is_stub(ov):
            sections.append(f"\n---\n\n{ov.read_text(encoding='utf-8')}")

    # Integral coherence
    ic = hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md"
    if not is_stub(ic):
        sections.append(f"\n---\n\n{ic.read_text(encoding='utf-8')}")

    # Shadow analysis
    sa = hp / "_Synthesis" / "_SHADOW_ANALYSIS.md"
    if not is_stub(sa):
        sections.append(f"\n---\n\n{sa.read_text(encoding='utf-8')}")

    # Timeline section
    tl = read_timeline(hp)
    if tl:
        eras = sorted(set(e.era for e in tl if e.era))
        sig_count = sum(1 for e in tl if e.significance and e.significance >= 0.7)
        tl_lines = [f"\n## Timeline\n"]
        tl_lines.append(f"**Total events**: {len(tl)}  \n**Eras**: {', '.join(eras) if eras else 'none'}  \n**Significant events** (≥0.7): {sig_count}\n")
        recent = sorted(tl, key=lambda e: e.date or "", reverse=True)[:5]
        if recent:
            tl_lines.append("\n### Recent Events\n")
            for e in recent:
                sig = f" [{e.significance:.1f}/1.0]" if e.significance else ""
                tl_lines.append(f"- **{e.date or '???'}**{sig}: {e.title}")
                if e.description:
                    tl_lines.append(f"  _{e.description[:200]}_")
        sections.append("\n".join(tl_lines))

    brief_text = "\n".join(sections)

    if args.output:
        out_path = Path(args.output)
    else:
        briefs_dir = repo / "_RESEARCH" / "briefings"
        briefs_dir.mkdir(parents=True, exist_ok=True)
        out_path = briefs_dir / f"{holon.slug}_brief.md"

    if args.dry_run:
        print(bold(f"[DRY RUN] Would write brief: {out_path}"))
        print(dim(f"  Sections: {len(sections)}, ~{len(brief_text)} chars"))
        return

    out_path.write_text(brief_text, encoding="utf-8")
    print(green(f"✅ Brief written: {out_path}"))
    print(dim(f"   {len(sections)} sections, {len(brief_text):,} chars"))


# ─── search ───────────────────────────────────────────────────
def cmd_search(args):
    """Full-text search across all content using the SQLite FTS5 + BM25 Hybrid engine."""
    from lib.search import SearchIndex
    from lib.paths import find_repo_root
    import os

    repo = find_repo_root()
    db_path = str(repo / ".holos_index.db")

    if not os.path.exists(db_path):
        print(yellow("⚠️ No indexed database found. Building index first..."))
        from lib.holon import discover_holons
        from lib.validate import parse_frontmatter
        with SearchIndex(db_path) as index:
            for h in discover_holons():
                content_parts = []
                profile_path = h.path / "_PROFILE.md"
                if profile_path.exists():
                    _, content = parse_frontmatter(profile_path)
                    content_parts.append(content)
                for q in QUADRANT_NAMES:
                    q_ov = h.path / q / "_focal" / "_OVERVIEW.md"
                    if q_ov.exists():
                        _, content = parse_frontmatter(q_ov)
                        content_parts.append(content)
                if content_parts:
                    index.add_document(h.holon_id, "\n\n".join(content_parts))
        print(green("✅ Index populated successfully."))

    with SearchIndex.open_readonly(db_path) as index:
        query = args.query
        limit = args.limit or 20
        use_semantic = getattr(args, "semantic", False)
        use_hybrid = getattr(args, "hybrid", False)

        if use_semantic or use_hybrid:
            try:
                from lib.embeddings import embed_query
                query_vector = embed_query(query)
                alpha = 0.3 if use_semantic else 0.5
                results = index.search_hybrid(query, query_vector=query_vector, top_k=limit, alpha=alpha)
            except ImportError:
                print(yellow("⚠️ Embeddings not installed. Falling back to keyword search."))
                results = index.search_keyword(query, top_k=limit)
            except Exception as e:
                print(yellow(f"⚠️ Embedding failed: {e}. Falling back to keyword search."))
                results = index.search_keyword(query, top_k=limit)
        else:
            results = index.search_keyword(query, top_k=limit)

        if args.json:
            out(results, as_json=True)
            return

        if not results:
            print(yellow(f"No results found for query: '{query}'"))
            return

        import re
        terms = query.split()
        print(bold(f"\n🔍  Search Results for '{query}' ({len(results)} matches):\n"))
        for i, r in enumerate(results, 1):
            print(cyan(f"  {r['holon_id']}"))
            score_line = f"    Score: {r['score']}"
            if "keyword_score" in r:
                score_line += f" | KW: {r['keyword_score']} | Sem: {r['semantic_score']}"
            else:
                score_line += f" | Rank: {r.get('rank', i)}"
            print(dim(score_line))
            content = r.get("content", "")
            match_idx = 0
            content_lower = content.lower()
            if terms:
                first_term = terms[0].lower()
                first_match = content_lower.find(first_term)
                if first_match != -1:
                    match_idx = max(0, first_match - 40)
            
            snippet = content[match_idx:match_idx + 240].replace("\n", " ").strip()
            if match_idx > 0:
                snippet = "..." + snippet
            if match_idx + 240 < len(content):
                snippet = snippet + "..."
                
            highlighted = snippet
            for t in terms:
                highlighted = re.sub(re.escape(t), bold(t), highlighted, flags=re.IGNORECASE)
            print(f"    {highlighted}")
            print()


def cmd_update_meta(args):
    import yaml
    from lib.holon import find_holon_by_id, write_meta
    from lib.transitions import execute_state_transition

    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Holon not found: {args.holon_id}"))
        return 1

    meta_path = holon.path / "_meta.yaml"
    if not meta_path.exists():
        print(red(f"❌ _meta.yaml missing for {args.holon_id}"))
        return 1

    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = yaml.safe_load(f) or {}
    except Exception as e:
        print(red(f"❌ YAML parse error: {e}"))
        return 1

    key = args.key
    value = args.value

    try:
        updated, logs = execute_state_transition(meta, key, value)
        write_meta(holon.path, updated)
        print(green(f"✅ Successfully updated {key} to '{value}' for {args.holon_id}."))
        if logs:
            print(dim("\nCascading changes applied:"))
            for log in logs:
                print(cyan(f"  → {log}"))
        return 0
    except ValueError as e:
        print(red(f"❌ Transition error: {e}"))
        return 1


def cmd_graph(args):
    from lib.graph import generate_holonic_graph
    from pathlib import Path
    
    html_out = Path(args.html_out)
    svg_out = Path(args.svg_out)
    
    html_out.parent.mkdir(parents=True, exist_ok=True)
    svg_out.parent.mkdir(parents=True, exist_ok=True)

    print(bold(f"Compiling holonic knowledge graph across all {len(list(discover_holons()))} active holons..."))
    nodes, edges = generate_holonic_graph(html_out, svg_out)
    
    print(green(f"✅ Success! Graph compiled with {len(nodes)} nodes and {len(edges)} relations."))
    print(cyan(f"  → Interactive HTML: {html_out}"))
    print(cyan(f"  → Static SVG Vector: {svg_out}"))
    return 0


def cmd_gaps(args):
    from lib.holon import discover_holons
    from lib.synthesis import is_stub
    
    print(bold(f"\nHierarchic Gap-Crawler active. Analyzing {len(list(discover_holons()))} taxonomy targets...\n"))
    gaps_found = 0
    for h in discover_holons():
        profile = h.path / "_PROFILE.md"
        meta = h.path / "_meta.yaml"
        if not meta.exists():
            print(red(f"  ❌ {h.name} ({h.holon_id}): _meta.yaml is missing!"))
            gaps_found += 1
        elif profile.exists() and is_stub(profile):
            print(yellow(f"  ⚠️  {h.name} ({h.holon_id}): _PROFILE.md is an unpopulated stub"))
            gaps_found += 1
            
    if gaps_found == 0:
        print(green("✅ Perfect coverage! Zero gaps or stubs detected in the taxonomy."))
    else:
        print(yellow(f"\nCompleted. Found {gaps_found} gaps/stubs across the holarchy."))
    return 0


def cmd_explore(args):
    holons = sorted(discover_holons(), key=lambda h: h.holon_id)
    while True:
        choices = [(f"{h.name} ({h.holon_id})", h.holon_id) for h in holons]
        choices.append(("Exit explore mode", "__EXIT__"))
        try:
            q = [inquirer.List("holon", message="Select a holon to inspect", choices=choices)]
            answer = inquirer.prompt(q)
        except (KeyboardInterrupt, Exception):
            print(yellow("\nExiting explore mode."))
            return 0
        if not answer or answer["holon"] == "__EXIT__":
            print("Exiting explore mode.")
            return 0

        h = find_holon_by_id(answer["holon"])
        if not h:
            print(red(f"Holon not found: {answer['holon']}"))
            continue

        while True:
            print(bold(f"\n{'='*60}"))
            print(bold(f"  {h.name}"))
            print(bold(f"{'='*60}"))
            print(f"  {cyan('ID:')}       {h.holon_id}")
            print(f"  {cyan('Path:')}     {h.relative_path}")
            print(f"  {cyan('Scale:')}    {h.scale_code}  {cyan('Type:')}  {h.type_code}")

            meta = h.meta or {}
            stage = meta.get("stage", {})
            cog = stage.get("center_of_gravity", [])
            cog_str = ", ".join(cog) if cog else yellow("—")
            print(f"  {cyan('Stage:')}    {cog_str}")

            ds = meta.get("drives_and_shadows", {}) or {}
            drives = ds.get("drives", {}) or {}
            mom = drives.get("momentum", yellow("—"))
            ine = drives.get("inertia", yellow("—"))
            print(f"  {cyan('Momentum:')} {mom}")
            print(f"  {cyan('Inertia:')}  {ine}")

            sub_count = sum(1 for other in holons if other.canonical_parent == h.holon_id)
            print(f"  {cyan('Subs:')}     {sub_count}")

            actions = [
                ("View profile", "profile"),
                ("View gaps", "gaps"),
                ("Back to holon list", "back"),
                ("Exit explore mode", "exit"),
            ]
            try:
                aq = [inquirer.List("action", message="Action", choices=actions)]
                a_ans = inquirer.prompt(aq)
            except (KeyboardInterrupt, Exception):
                print(yellow("\nReturning to holon list..."))
                break
            if not a_ans:
                break

            a = a_ans["action"]
            if a == "profile":
                p = h.path / "_PROFILE.md"
                if p.exists():
                    print(bold(f"\n--- {h.name} PROFILE ---\n"))
                    print(p.read_text(encoding="utf-8"))
                else:
                    print(yellow(f"\nNo _PROFILE.md found for {h.holon_id}"))
                input(bold("\nPress Enter to continue..."))
            elif a == "gaps":
                mp = h.path / "_meta.yaml"
                pp = h.path / "_PROFILE.md"
                print(bold(f"\n--- Gaps: {h.name} ---\n"))
                if not mp.exists():
                    print(red("  ❌ _meta.yaml missing"))
                else:
                    print(green("  ✓ _meta.yaml present"))
                if not pp.exists():
                    print(red("  ❌ _PROFILE.md missing"))
                else:
                    content = pp.read_text(encoding="utf-8")
                    if len(content.strip()) < 50:
                        print(yellow("  ⚠  _PROFILE.md is a stub"))
                    else:
                        print(green("  ✓ _PROFILE.md populated"))
                input(bold("\nPress Enter to continue..."))
            elif a == "back":
                break
            elif a == "exit":
                print("Exiting explore mode.")
                return 0


def cmd_context_pack(args):
    from lib.holon import find_holon_by_id
    from lib.synthesis import collect_scale_coupled_context
    
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Holon not found: {args.holon_id}"))
        return 1
        
    print(bold(f"# Dynamic Scale-Coupled Context Bundle: {args.holon_id}\n"))
    coupled = collect_scale_coupled_context(holon)
    
    print(cyan("## Parent collective (LL/LR) inherited context:"))
    print(coupled.get("parent_context", "(No parent)"))
    print()
    print(cyan("## Children individual (UL/UR) aggregated context:"))
    print(coupled.get("constituent_context", "(No children)"))
    return 0


def cmd_view(args):
    from lib.holon import find_holon_by_id
    
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Holon not found: {args.holon_id}"))
        return 1
        
    path = holon.path
    if args.quadrant:
        path = path / args.quadrant / "_focal" / "_OVERVIEW.md"
    else:
        path = path / "_PROFILE.md"
        
    if not path.exists():
        print(red(f"❌ Document not found at: {path}"))
        return 1
        
    print(bold(f"\nReading {path.name}...\n"))
    print(path.read_text(encoding="utf-8"))
    return 0


def cmd_prompts(args):
    """List all pending *.prompt.md synthesis prompts across the repo."""
    import re as _re
    repo = find_repo_root()
    _skip = {
        ".git", "__pycache__", "99_ARCHIVE", "_DRY_RUN_AUDIT", "_MIGRATION_STAGING",
        "node_modules", ".cache",
    }

    from lib.paths import vault_dir
    search_roots = [vault_dir(), repo / "_RESEARCH", repo / "_THEORY"]
    prompts = []
    for search_root in search_roots:
        if not search_root.exists():
            continue
        for fpath in search_root.rglob("*.prompt.md"):
            if any(part in _skip for part in fpath.parts):
                continue
            prompts.append(fpath)

    prompts.sort()

    if args.json:
        results = []
        for p_path in prompts:
            try:
                content = p_path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                content = ""
            # Extract Output Targets lines (lines starting with "- **`")
            targets = [
                line.strip().lstrip("- **`").split("`")[0]
                for line in content.splitlines()
                if line.strip().startswith("- **`")
            ]
            results.append({
                "path": str(p_path.relative_to(repo)),
                "output_targets": targets,
            })
        out(results, as_json=True)
        return

    # Filter by holon_id if requested
    filter_id = getattr(args, "holon_id", None)

    if not prompts:
        print(yellow("No *.prompt.md files found in the repository."))
        return

    print(bold(f"\n📋  Pending Synthesis Prompts ({len(prompts)} found)\n"))
    shown = 0
    for p_path in prompts:
        rel = str(p_path.relative_to(repo))
        try:
            content = p_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            content = ""

        # Extract the prompt title (first H1)
        title_match = _re.search(r"^# (.+)", content, _re.MULTILINE)
        title = title_match.group(1) if title_match else p_path.name

        # Extract holon id from context block
        hid_match = _re.search(r"\*\*Holon.*?ID[:\s]+([H][.\w]+)\)", content)
        if not hid_match:
            hid_match = _re.search(r"ID: ([H][.\w]+)", content)
        hid = hid_match.group(1) if hid_match else "—"

        if filter_id and filter_id.lower() not in hid.lower() and filter_id.lower() not in rel.lower():
            continue

        # Extract output target paths
        targets = [
            line.strip().lstrip("- **`").split("`")[0]
            for line in content.splitlines()
            if line.strip().startswith("- **`")
        ]

        print(f"  {cyan(rel)}")
        print(f"    {dim('Holon:')} {hid}   {dim('Prompt:')} {title}")
        if targets:
            for t in targets:
                print(f"    {dim('→')} {t}")
        print()
        shown += 1

    if shown == 0 and filter_id:
        print(yellow(f"No prompts matched holon_id filter: {filter_id}"))


# ─── stage ────────────────────────────────────────────────────
def cmd_stage(args):
    """Stage a file for evidence ingestion."""
    from lib.holon import find_holon_by_id

    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1

    src = Path(args.source)
    if not src.exists():
        print(red(f"Source file not found: {src}"))
        return 1

    staging_dir = holon.path / "_Evidence" / ".staging"
    staging_dir.mkdir(parents=True, exist_ok=True)

    dest = staging_dir / src.name
    shutil.copy2(str(src), str(dest))
    print(green(f"Staged {src.name} -> {dest}"))
    return 0


def cmd_stage_list(args):
    """List staged files for a holon."""
    from lib.holon import find_holon_by_id

    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1

    staging_dir = holon.path / "_Evidence" / ".staging"
    if not staging_dir.exists():
        print(yellow(f"No staging directory for {args.holon_id}"))
        return 0

    files = list(staging_dir.iterdir())
    if not files:
        print(yellow(f"Staging directory is empty for {args.holon_id}"))
        return 0

    print(bold(f"Staged files for {args.holon_id}:"))
    for f in sorted(files):
        size = f.stat().st_size
        print(f"  {cyan(f.name)} ({size} bytes)")
    return 0


def cmd_stage_promote(args):
    """Promote a staged file to the proper _Evidence/ subdirectory."""
    from lib.holon import find_holon_by_id

    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"Holon not found: {args.holon_id}"))
        return 1

    staging_dir = holon.path / "_Evidence" / ".staging"
    src = staging_dir / args.filename
    if not src.exists():
        print(red(f"Staged file not found: {args.filename}"))
        return 1

    ev_type = args.ev_type
    valid_types = ["Primary", "Secondary", "AI_Generated", "Datasets", "Images"]
    if ev_type not in valid_types:
        print(red(f"Invalid evidence type. Choose from: {valid_types}"))
        return 1

    target_dir = holon.path / "_Evidence" / ev_type
    target_dir.mkdir(parents=True, exist_ok=True)
    dest = target_dir / args.filename

    shutil.move(str(src), str(dest))
    print(green(f"Promoted {args.filename} -> {dest}"))
    return 0


# ─── axis / line / resonate (Developmental Axes) ───────────────
def cmd_axis(args):
    """List all developmental axes with stage counts and applicability."""
    from lib.taxonomy import developmental_axes
    axes = developmental_axes()
    if not axes:
        print(dim("No developmental axes defined in taxonomy."))
        return 0
    if args.json:
        out(axes, as_json=True)
        return 0
    print(bold(f"Developmental Axes ({len(axes)})\n"))
    for aid, ainfo in sorted(axes.items()):
        stages = ainfo.get("stages", [])
        applies = ainfo.get("applies_to_default", [])
        label = ainfo.get("label", "")
        desc = ainfo.get("description", "")
        print(f"  {cyan(aid):42s} {len(stages):2d} stages  {len(applies):2d} types")
        if label:
            print(f"  {'':42s} {dim(label)}")
    return 0


def cmd_line(args):
    """Show detailed lineage for a developmental axis."""
    from lib.taxonomy import developmental_axes
    from lib.holon import discover_holons
    axes = developmental_axes()
    if args.axis not in axes:
        print(red(f"Axis not found: {args.axis}"))
        print(yellow(f"Available: {', '.join(sorted(axes.keys()))}"))
        return 1
    axis = axes[args.axis]
    stages = axis.get("stages", [])
    stage_labels = axis.get("stage_labels", {})
    if args.json:
        out(axis, as_json=True)
        return 0
    print(bold(f"Axis: {axis.get('label', args.axis)}"))
    if axis.get("description"):
        print(f"  {dim(axis['description'])}")
    print(bold(f"\nStage Lineage ({len(stages)} stages):"))
    for i, s in enumerate(stages):
        label = stage_labels.get(s, s)
        arrow = " → " if i > 0 else "   "
        print(f"  {arrow}{cyan(s):30s} {label}")
    holons = list(discover_holons())
    print(bold(f"\nHolons by Stage (top 5 each):"))
    for s in stages:
        at_stage = [h for h in holons if s in h.center_of_gravity]
        if at_stage:
            names = ", ".join(h.holon_id for h in at_stage[:5])
            tail = f" (+{len(at_stage)-5} more)" if len(at_stage) > 5 else ""
            print(f"  {cyan(s):30s} {names}{dim(tail)}")
    return 0


def cmd_resonate(args):
    """Show cross-axis resonance — holons appearing on multiple axes."""
    from lib.taxonomy import developmental_axes
    from lib.holon import discover_holons
    axes = developmental_axes()
    if not axes:
        print(dim("No developmental axes found."))
        return 0
    # Build holon-to-axes mapping
    holon_axes: dict[str, list[str]] = {}
    holons = {h.holon_id: h for h in discover_holons()}
    for aid, ainfo in axes.items():
        stages = set(ainfo.get("stages", []))
        for hid, h in holons.items():
            h_stages = set(h.center_of_gravity)
            if h_stages & stages:
                holon_axes.setdefault(hid, []).append(aid)
    multi = {hid: alist for hid, alist in holon_axes.items() if len(alist) > 1}
    if args.json:
        out(multi, as_json=True)
        return 0
    if not multi:
        print(dim("No cross-axis resonance found."))
        return 0
    print(bold(f"Cross-Axis Resonance ({len(multi)} holons on 2+ axes)\n"))
    for hid in sorted(multi, key=lambda k: len(multi[k]), reverse=True):
        axes_str = ", ".join(cyan(a) for a in multi[hid])
        h = holons.get(hid)
        name = f" ({h.name})" if h else ""
        print(f"  {hid}{dim(name)}  →  {axes_str}")
    return 0


# ─── motif create (CLI-guided) ─────────────────────────────────
def cmd_motif_create(args):
    """Create a new motif via guided CLI prompts."""
    import inquirer
    from lib import bridges as br
    questions = [
        inquirer.Text("slug", message="Motif slug (e.g. 'rise-and-fall')"),
        inquirer.Text("label", message="Display label"),
        inquirer.Text("description", message="Description"),
        inquirer.Text("domains", message="Domains (comma-separated)"),
        inquirer.Text("exemplars", message="Exemplars (comma-separated)"),
    ]
    answers = inquirer.prompt(questions)
    if not answers:
        return 1
    domains = [d.strip() for d in answers["domains"].split(",") if d.strip()]
    exemplars = [e.strip() for e in answers["exemplars"].split(",") if e.strip()]
    ok, msg = br.scaffold_motif(
        answers["slug"],
        label=answers["label"],
        description=answers["description"],
        domains=domains,
        exemplars=exemplars,
    )
    if args.json:
        out({"ok": ok, "message": msg}, as_json=True)
        return 0
    print(green(msg) if ok else red(msg))
    return 0 if ok else 1


# ─── kb elevate ─────────────────────────────────────────────────
def cmd_kb_elevate(args):
    """Promote a holon's KB verification_status from ai-synthesized to reviewed."""
    from lib import kb as kbmod
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"Not found: {args.holon_id}"))
        return 1
    kb = kbmod.load_kb(holon.path)
    if not kb:
        # Create one with defaults and promote
        kb = kbmod.default_kb()
        kbmod.write_kb(holon.path, kb)
    kb_meta = kb.get("kb", {})
    current = kb_meta.get("verification_status", "unknown")
    if current == "reviewed":
        print(yellow(f"Already reviewed: {holon.holon_id}"))
        return 0
    if "kb" not in kb:
        kb["kb"] = {}
    kb["kb"]["verification_status"] = "reviewed"
    kbmod.write_kb(holon.path, kb)
    kbmod.append_event(holon.path, agent=getattr(args, "agent", "cli:user"),
                       action="kb-elevate", target="_kb.yaml", status="reviewed")
    print(green(f"✅ {holon.holon_id}: {current} → reviewed"))
    return 0


# ─── investigation (scaffold, list, show) ─────────────────────
def cmd_investigation(args):
    """Manage research investigations (create/list/show)."""
    from datetime import datetime
    sub = args.investigation_cmd
    repo = find_repo_root()
    inv_dir = repo / "_RESEARCH" / "investigations"
    if sub == "list":
        files = sorted(inv_dir.glob("*.md"))
        if args.json:
            out([f.name for f in files], as_json=True)
            return 0
        if not files:
            print(dim("No investigations yet."))
            return 0
        print(bold(f"Investigations ({len(files)}):\n"))
        for f in files:
            print(f"  {cyan(f.stem)}")
        return 0
    elif sub == "create":
        import inquirer
        questions = [
            inquirer.Text("slug", message="Investigation slug (e.g. 'deep-state-india')"),
            inquirer.Text("title", message="Title"),
            inquirer.Text("focus", message="Research focus/question"),
        ]
        answers = inquirer.prompt(questions)
        if not answers:
            return 1
        filepath = inv_dir / f"{answers['slug']}.md"
        if filepath.exists() and not getattr(args, "force", False):
            print(yellow(f"Investigation exists: {filepath.name}. Use --force to overwrite."))
            return 1
        content = f"""---
title: "{answers['title']}"
slug: {answers['slug']}
focus: "{answers['focus']}"
created: {datetime.now().strftime('%Y-%m-%d')}
status: draft
---

# {answers['title']}

**Focus:** {answers['focus']}

## Preliminary

_What do we already know?_

## Analysis

## Staging

## Open Questions

## Next Steps
"""
        filepath.write_text(content)
        print(green(f"Created investigation: {filepath.relative_to(repo)}"))
        return 0
    elif sub == "show":
        filepath = inv_dir / f"{args.slug}.md"
        if not filepath.exists():
            print(red(f"Investigation not found: {args.slug}"))
            return 1
        text = filepath.read_text()
        if args.json:
            out({"slug": args.slug, "content": text}, as_json=True)
            return 0
        print(text)
        return 0
    else:
        print(red(f"Unknown investigation subcommand: {sub}"))
        return 1


# ─── research center gateway ───────────────────────────────────
def cmd_research(args):
    """Research center gateway — overview of briefings, investigations, slices."""
    from lib.holon import discover_holons
    repo = find_repo_root()
    briefings = list((repo / "_RESEARCH" / "briefings").glob("*.md"))
    investigations = list((repo / "_RESEARCH" / "investigations").glob("*.md"))
    slices = list((repo / "_RESEARCH" / "stage_slices").glob("*.md"))
    if args.json:
        out({
            "briefing_count": len(briefings),
            "investigation_count": len(investigations),
            "stage_slice_count": len(slices),
        }, as_json=True)
        return 0
    print(bold("\n🧪 Research Center"))
    print(f"  {cyan('Briefings:')}       {len(briefings)} files")
    print(f"  {cyan('Investigations:')}   {len(investigations)} files")
    print(f"  {cyan('Stage Slices:')}     {len(slices)} files")
    print(f"\n  {dim('holos investigation list')}  — list investigations")
    print(f"  {dim('holos brief <holon_id>')}     — generate a brief")
    print()
    return 0


# ─── joints (open-joints kanban — per 08.8.33 §4.3) ──────────
def cmd_joints(args):
    """Open-joints kanban — track R&D open joints with status, tags, linked holons, priority.

    Usage:
        holos joints                          — show the kanban board
        holos joints list [--status <S>] [--series <S>] [--tag <T>] [--priority <P>] [--holon <H>]
        holos joints show <joint_id>
        holos joints stats
        holos joints tag <joint_id> <tag>
        holos joints untag <joint_id> <tag>
        holos joints link <joint_id> <holon_id>
        holos joints unlink <joint_id> <holon_id>
        holos joints same-as <joint_id> <other_id>
        holos joints by-tag
        holos joints by-holon
    """
    from lib.open_joints import OpenJointsKanban, ALL_STATUSES, STATUS_TO_EMOJI
    k = OpenJointsKanban()
    k.load()

    sub = getattr(args, "joints_cmd", None) or "board"

    if sub == "list":
        joints = k.list_joints(
            status=args.status,
            series=args.series,
            tag=args.tag,
            linked_holon=args.holon,
            priority=args.priority,
        )
        if args.json:
            out({"count": len(joints), "joints": [j.to_dict() for j in joints]}, as_json=True)
            return 0
        print(bold(f"\n📋 Open Joints ({len(joints)} match)"))
        if not joints:
            print(dim("  (no joints match the filters)"))
        else:
            print(k.format_list(joints, brief=not args.verbose))
        print()
        return 0

    if sub == "show":
        joint = k.get_joint(args.joint_id)
        if not joint:
            print(red(f"Joint not found: {args.joint_id}"))
            return 1
        if args.json:
            out(joint.to_dict(), as_json=True)
            return 0
        print(k.format_joint(joint, verbose=True))
        # Also show same-as joints
        same_as = k.get_same_as(args.joint_id)
        if same_as:
            print(f"\n  {dim('Same-as joints:')}")
            for s in same_as:
                print(f"    {STATUS_TO_EMOJI.get(s.status, '?')} {s.joint_id}: {s.question[:80]}")
        print()
        return 0

    if sub == "stats":
        s = k.stats()
        if args.json:
            out(s, as_json=True)
            return 0
        print(bold("\n📊 Open-Joints Statistics"))
        print(f"  {cyan('Total joints:')}    {s['total']}")
        print(f"  {cyan('By status:')}")
        for status, count in sorted(s["by_status"].items(), key=lambda x: -x[1]):
            emoji = STATUS_TO_EMOJI.get(status, "?")
            print(f"    {emoji} {status}: {count}")
        print(f"  {cyan('By priority:')}")
        for priority, count in sorted(s["by_priority"].items(), key=lambda x: -x[1]):
            print(f"    {priority}: {count}")
        print(f"  {cyan('Series count:')}    {s['series_count']}")
        print(f"  {cyan('Tag count:')}       {s['tag_count']}")
        print(f"  {cyan('Linked holons:')}   {s['linked_holons_count']}")
        print(f"  {dim(s['last_updated'])}")
        print()
        return 0

    if sub == "tag":
        if k.add_tag(args.joint_id, args.tag):
            k.save()
            print(green(f"✓ Tagged {args.joint_id} with #{args.tag}"))
            return 0
        else:
            print(red(f"Joint not found: {args.joint_id}"))
            return 1

    if sub == "untag":
        if k.remove_tag(args.joint_id, args.tag):
            k.save()
            print(green(f"✓ Removed tag #{args.tag} from {args.joint_id}"))
            return 0
        else:
            print(red(f"Joint or tag not found"))
            return 1

    if sub == "link":
        if k.link_holon(args.joint_id, args.holon_id):
            k.save()
            print(green(f"✓ Linked {args.joint_id} → {args.holon_id}"))
            return 0
        else:
            print(red(f"Joint not found: {args.joint_id}"))
            return 1

    if sub == "unlink":
        if k.unlink_holon(args.joint_id, args.holon_id):
            k.save()
            print(green(f"✓ Unlinked {args.joint_id} from {args.holon_id}"))
            return 0
        else:
            print(red(f"Joint or holon link not found"))
            return 1

    if sub == "same-as":
        if k.add_same_as(args.joint_id, args.other_id):
            k.save()
            print(green(f"✓ Marked {args.joint_id} same-as {args.other_id}"))
            return 0
        else:
            print(red(f"Joint(s) not found"))
            return 1

    if sub == "by-tag":
        if args.json:
            out({"tags": {t: [j.to_dict() for j in js] for t, js in k._joints_by_tag.items()}}, as_json=True)
            return 0
        print(k.format_by_tag())
        return 0

    if sub == "by-holon":
        if args.json:
            out({"holons": {h: [j.to_dict() for j in js] for h, js in k._joints_by_holon.items()}}, as_json=True)
            return 0
        print(k.format_by_holon())
        return 0

    # Default: board view
    if args.json:
        out({"joints": [j.to_dict() for j in k.joints]}, as_json=True)
        return 0
    print(k.format_kanban())
    return 0


# ─── theory-docs (per the _THEORY doc schema pass, 2026-07-04) ──────────
def cmd_theory_docs(args):
    """_THEORY/ doc management — list, show, validate, lint, fix.

    This is the canonical interface for AI agents to manage _THEORY/ docs without
    using native read/write tools. Per the _THEORY doc schema pass (2026-07-04).

    Usage:
        holos theory-docs                              — show stats
        holos theory-docs list [--realm R] [--status S] [--tag T] [--subdir D]
        holos theory-docs show <relative_path>
        holos theory-docs validate [<relative_path>]   — validate one or all docs
        holos theory-docs lint [<relative_path>]       — lint one or all docs
        holos theory-docs fix [--dry-run] [<relative_path>]  — auto-fix common issues
    """
    from lib.theory_docs import TheoryDocRegistry
    reg = TheoryDocRegistry()
    reg.load()

    sub = getattr(args, "theory_docs_cmd", None) or "stats"

    if sub == "list":
        docs = reg.list_docs(
            realm=args.realm,
            subdir=args.subdir,
            status=args.status,
            tag=args.tag,
        )
        if args.json:
            out({"count": len(docs), "docs": [d.to_dict() for d in docs]}, as_json=True)
            return 0
        print(bold(f"\n📄 _THEORY Docs ({len(docs)} match)"))
        if not docs:
            print(dim("  (no docs match the filters)"))
        else:
            print(reg.format_list(docs, brief=not args.verbose))
        print()
        return 0

    if sub == "show":
        doc = reg.get_doc(args.path)
        if not doc:
            print(red(f"Doc not found: {args.path}"))
            return 1
        if args.json:
            out(doc.to_dict(), as_json=True)
            return 0
        print(reg.format_doc(doc, verbose=True))
        print()
        return 0

    if sub == "validate":
        if args.path:
            doc = reg.get_doc(args.path)
            if not doc:
                print(red(f"Doc not found: {args.path}"))
                return 1
            issues = reg.validate_doc(doc)
            if args.json:
                out({"path": args.path, "issues": [i.to_dict() for i in issues]}, as_json=True)
                return 0
            if not issues:
                print(green(f"✅ {args.path} passes validation"))
            else:
                print(f"📄 {args.path}:")
                for i in issues:
                    icon = {"error": "🚨", "warning": "⚠️", "info": "ℹ️"}.get(i.severity, "?")
                    field_str = f" (field: {i.field})" if i.field else ""
                    print(f"   {icon} [{i.rule}] {i.message}{field_str}")
            print()
            return 0 if not any(i.severity == "error" for i in issues) else 1
        else:
            issues_by_doc = reg.validate_all()
            if args.json:
                out({"docs_with_issues": len(issues_by_doc),
                     "issues": {k: [i.to_dict() for i in v] for k, v in issues_by_doc.items()}}, as_json=True)
                return 0
            print(reg.format_validation_report(issues_by_doc))
            return 0 if not issues_by_doc else 1

    if sub == "lint":
        if args.path:
            doc = reg.get_doc(args.path)
            if not doc:
                print(red(f"Doc not found: {args.path}"))
                return 1
            issues = reg.lint_doc(doc)
            if args.json:
                out({"path": args.path, "issues": [i.to_dict() for i in issues]}, as_json=True)
                return 0
            if not issues:
                print(green(f"✅ {args.path} passes linting"))
            else:
                print(f"📄 {args.path}:")
                for i in issues:
                    icon = {"error": "🚨", "warning": "⚠️", "info": "ℹ️"}.get(i.severity, "?")
                    print(f"   {icon} [{i.rule}] {i.message}")
            print()
            return 0
        else:
            issues_by_doc = reg.lint_all()
            if args.json:
                out({"docs_with_issues": len(issues_by_doc),
                     "issues": {k: [i.to_dict() for i in v] for k, v in issues_by_doc.items()}}, as_json=True)
                return 0
            print(bold(f"\n🔍 Linting {len(reg.docs)} docs..."))
            if not issues_by_doc:
                print(green("✅ All docs pass linting"))
            else:
                print(reg.format_validation_report(issues_by_doc))
            print()
            return 0

    if sub == "fix":
        if args.path:
            doc = reg.get_doc(args.path)
            if not doc:
                print(red(f"Doc not found: {args.path}"))
                return 1
            fixes = reg.fix_doc(doc, dry_run=args.dry_run)
            if args.json:
                out({"path": args.path, "fixes": fixes, "dry_run": args.dry_run}, as_json=True)
                return 0
            if not fixes:
                print(dim(f"No fixes needed for {args.path}"))
            else:
                action = "Would fix" if args.dry_run else "Fixed"
                print(green(f"✓ {action} {args.path}:"))
                for fix in fixes:
                    print(f"   - {fix}")
            print()
            return 0
        else:
            fixes_by_doc = reg.fix_all(dry_run=args.dry_run)
            if args.json:
                out({"docs_fixed": len(fixes_by_doc), "fixes": fixes_by_doc, "dry_run": args.dry_run}, as_json=True)
                return 0
            if not fixes_by_doc:
                print(dim("No fixes needed for any doc"))
            else:
                action = "Would fix" if args.dry_run else "Fixed"
                print(bold(f"\n🔧 {action} {len(fixes_by_doc)} docs:"))
                for doc_path, fixes in sorted(fixes_by_doc.items()):
                    print(green(f"  ✓ {doc_path}:"))
                    for fix in fixes:
                        print(f"      - {fix}")
            print()
            return 0

    # ── Graphical commands (per 08.8.34 §4) ──
    if sub == "tree":
        if args.json:
            out(reg.get_tree(), as_json=True)
            return 0
        print(reg.format_tree())
        return 0

    if sub == "lineage":
        if args.descendants:
            result = reg.get_lineage(args.path, to_anchor=False)
            if args.json:
                out(result, as_json=True)
                return 0
            if not result:
                print(red(f"Doc not found: {args.path}"))
                return 1
            print(f"📄 Descendants of {result['doc']}:")
            for d in result.get("descendants", []):
                print(f"   → {d['doc']} ({d['doc_id'] or 'no-id'}): {d['title'][:60]}")
            print()
            return 0
        else:
            if args.json:
                result = reg.get_lineage(args.path, to_anchor=True)
                out(result, as_json=True)
                return 0
            print(reg.format_lineage(args.path))
            return 0

    if sub == "subgraph":
        depth = getattr(args, "depth", 2)
        if args.json:
            result = reg.get_subgraph(args.path, depth)
            out(result, as_json=True)
            return 0
        print(reg.format_subgraph(args.path, depth))
        return 0

    if sub == "graph":
        if args.filter == "red-team":
            if args.json:
                out({"pairs": reg.get_red_team_pairs()}, as_json=True)
                return 0
            print(reg.format_red_team_pairs())
            return 0
        else:
            graph = reg.build_graph()
            if args.json:
                out(graph, as_json=True)
                return 0
            print(bold(f"\n🕸️ Doc-Holon Graph: {len(graph['nodes'])} nodes, {len(graph['edges'])} edges"))
            # Count edges by type
            from collections import Counter
            type_counts = Counter(e["type"] for e in graph["edges"])
            print(f"   Edge types: {dict(type_counts)}")
            print()
            return 0

    # Default: stats
    s = reg.stats()
    if args.json:
        out(s, as_json=True)
        return 0
    print(bold("\n📊 _THEORY Docs Statistics"))
    print(f"  {cyan('Total docs:')}          {s['total']}")
    print(f"  {cyan('With frontmatter:')}    {s['with_frontmatter']}")
    print(f"  {cyan('Without frontmatter:')} {s['without_frontmatter']}")
    print(f"  {cyan('With doc_id:')}         {s['with_doc_id']}")
    print(f"  {cyan('Unique doc_ids:')}      {s['doc_ids_count']}")
    print()
    print(f"  {cyan('By realm:')}")
    for realm, count in sorted(s["by_realm"].items(), key=lambda x: -x[1]):
        print(f"    {realm}: {count}")
    print()
    print(f"  {cyan('By subdir:')}")
    for subdir, count in sorted(s["by_subdir"].items()):
        print(f"    {subdir}: {count}")
    print()
    print(f"  {cyan('By status:')}")
    for status, count in sorted(s["by_status"].items(), key=lambda x: -x[1]):
        print(f"    {status}: {count}")
    print()
    return 0


# ─── archetypes (per 08.8.41) ────────────────────────────────
def cmd_archetypes(args):
    """The 22-archetype navigator — interactive 7×3 grid + the Choice.

    Usage:
        holos archetypes                          — show the grid
        holos archetypes show <number>            — full detail (1-22)
        holos archetypes vertical <role>          — 3 variants (M/P/C/E/S/T/G/Ch)
        holos archetypes complex <mind|body|spirit>
        holos archetypes grid                     — the full 7×3 grid
        holos archetypes protocol                 — 5-phase → archetype mapping
        holos archetypes couplings                — bidirectional Mind↔Body↔Spirit edges
        holos archetypes list                     — list all 22 (brief)
    """
    from lib.archetypes import ArchetypeRegistry
    reg = ArchetypeRegistry()
    reg.load()

    sub = getattr(args, "archetypes_cmd", None) or "grid"

    if sub == "show":
        arch = reg.get(args.number)
        if not arch:
            print(red(f"Archetype not found: {args.number}"))
            return 1
        if args.json:
            out(arch.to_dict(), as_json=True)
            return 0
        print(reg.format_show(args.number))
        return 0

    if sub == "vertical":
        role = args.role.upper()
        if args.json:
            out({"role": role, "variants": [a.to_dict() for a in reg.get_vertical(role)]}, as_json=True)
            return 0
        print(reg.format_vertical(role))
        return 0

    if sub == "complex":
        complex_name = args.complex_name.capitalize()
        if args.json:
            out({"complex": complex_name, "archetypes": [a.to_dict() for a in reg.get_complex(complex_name)]}, as_json=True)
            return 0
        print(reg.format_complex(complex_name))
        return 0

    if sub == "grid":
        if args.json:
            out(reg.get_grid(), as_json=True)
            return 0
        print(reg.format_grid())
        return 0

    if sub == "protocol":
        if args.json:
            out(reg.get_protocol_mapping(), as_json=True)
            return 0
        print(reg.format_protocol())
        return 0

    if sub == "couplings":
        if args.json:
            out({"couplings": reg.get_couplings()}, as_json=True)
            return 0
        print(reg.format_couplings())
        return 0

    if sub == "list":
        if args.json:
            out({"archetypes": [a.to_dict() for a in reg.list_all()]}, as_json=True)
            return 0
        print(reg.format_list())
        return 0

    # Default: grid
    if args.json:
        out(reg.get_grid(), as_json=True)
        return 0
    print(reg.format_grid())
    return 0


# ─── file (the filesystem-replacement layer — per the user's directive) ──
def cmd_file(args):
    """File operations — the filesystem replacement for AI agents.

    All file operations on _THEORY/ and _CREATION/ go through this command.
    No direct filesystem access needed. Sandboxed to _THEORY/ and _CREATION/.

    Usage:
        holos file view <path> [--start N] [--end N]
        holos file list [dir] [--pattern *.md]
        holos file search <query> [dir]
        holos file create <path> --content <text> [--overwrite]
        holos file edit <path> --old <text> --new <text> [--all]
        holos file multi-edit <path> --edits <json>
        holos file append <path> --content <text>
        holos file move <old> <new>
        holos file delete <path> --confirm
        holos file exists <path>
    """
    from lib.file_ops import FileOps
    fo = FileOps()
    sub = getattr(args, "file_cmd", None) or "list"

    if sub == "view":
        result = fo.view(args.path, start_line=args.start or 0, end_line=args.end or 0)
        if args.json:
            out(result, as_json=True)
            return 0
        print(result["content"])
        return 0

    if sub == "list":
        result = fo.list_files(args.dir or "", args.pattern or "*.md")
        if args.json:
            out(result, as_json=True)
            return 0
        print(bold(f"\n📁 {result['dir']} ({result['count']} files)"))
        for f in result["files"]:
            print(f"   {f['lines']:>5} lines  {f['path']}")
        print()
        return 0

    if sub == "search":
        result = fo.search(args.query, args.dir or "", max_results=args.max or 50)
        if args.json:
            out(result, as_json=True)
            return 0
        print(bold(f"\n🔍 Search: '{args.query}' ({result['count']} results{' [truncated]' if result.get('truncated') else ''})"))
        for r in result["results"]:
            print(f"   {r['path']}:{r['line']}: {r['text']}")
        print()
        return 0

    if sub == "create":
        result = fo.create(args.path, args.content or "", overwrite=args.overwrite)
        if args.json:
            out(result, as_json=True)
            return 0
        print(green(f"✓ Created: {result['path']} ({result['bytes']} bytes, {result['lines']} lines)"))
        return 0

    if sub == "edit":
        result = fo.edit(args.path, args.old_str, args.new_str, replace_all=args.all)
        if args.json:
            out(result, as_json=True)
            return 0
        print(green(f"✓ Edited: {result['path']} ({result['replacements']} replacement(s))"))
        return 0

    if sub == "multi-edit":
        import json as _json
        edits = _json.loads(args.edits)
        result = fo.multi_edit(args.path, edits)
        if args.json:
            out(result, as_json=True)
            return 0
        print(green(f"✓ Multi-edited: {result['path']} ({result['edits_applied']} edit(s) applied)"))
        return 0

    if sub == "append":
        result = fo.append(args.path, args.content or "")
        if args.json:
            out(result, as_json=True)
            return 0
        print(green(f"✓ Appended: {result['path']} ({result['bytes']} bytes)"))
        return 0

    if sub == "move":
        result = fo.move(args.old_path, args.new_path)
        if args.json:
            out(result, as_json=True)
            return 0
        print(green(f"✓ Moved: {result['from']} → {result['to']}"))
        return 0

    if sub == "delete":
        result = fo.delete(args.path, confirm=args.confirm)
        if args.json:
            out(result, as_json=True)
            return 0
        print(green(f"✓ Deleted: {result['path']}"))
        return 0

    if sub == "exists":
        result = fo.exists(args.path)
        if args.json:
            out(result, as_json=True)
            return 0
        icon = "✅" if result["exists"] else "❌"
        kind = "file" if result["is_file"] else ("dir" if result["is_dir"] else "—")
        size = f"{result['size']} bytes" if result["is_file"] else ""
        print(f"  {icon} {result['path']} ({kind}) {size}")
        return 0

    # Default: list
    result = fo.list_files("", "*.md")
    if args.json:
        out(result, as_json=True)
        return 0
    print(bold(f"\n📁 All sandboxes ({result['count']} files)"))
    for f in result["files"][:20]:
        print(f"   {f['lines']:>5} lines  {f['path']}")
    if result["count"] > 20:
        print(f"   ... and {result['count'] - 20} more")
    print()
    return 0


# ─── catalyst + optimize (per 08.8.39 — the R&D-process protocol) ──────
def cmd_catalyst(args):
    """Record and track incoming catalysts through the 5-phase R&D protocol.

    Usage:
        holos catalyst --intake <description> [--source <text>] [--type <type>]
        holos catalyst --list
        holos catalyst --show <id>
        holos catalyst --resolve <id> [--experience <text>]
    """
    from datetime import datetime, timezone, timedelta
    ist = timezone(timedelta(hours=5, minutes=30))
    ts = datetime.now(ist).strftime("%Y-%m-%dT%H:%M:%S%z")
    repo = find_repo_root()
    catalyst_file = repo / "_THEORY" / "02_Ontology" / "_CATALYST_LOG.yaml"

    # Load existing catalysts
    import yaml as _yaml
    catalysts = []
    if catalyst_file.exists():
        with open(catalyst_file) as f:
            data = _yaml.safe_load(f) or {}
            catalysts = data.get("catalysts", [])

    if args.intake:
        cat_id = f"CAT-{len(catalysts) + 1:04d}"
        cat_type = args.type or "user-prompt"
        entry = {
            "id": cat_id,
            "description": args.intake,
            "source": args.source or "user",
            "type": cat_type,
            "status": "intake",
            "timestamp": ts,
            "phase": 1,  # starts at Phase 1 (Silence)
            "experience": None,
            "resolved_at": None,
        }
        catalysts.append(entry)
        with open(catalyst_file, "w") as f:
            _yaml.dump({"catalysts": catalysts}, f, sort_keys=False, default_flow_style=False)
        if args.json:
            out(entry, as_json=True)
            return 0
        print(green(f"✓ Catalyst recorded: {cat_id}"))
        print(f"   Description: {args.intake[:100]}")
        print(f"   Type: {cat_type}")
        print(f"   Status: intake (Phase 1 — Silence)")
        print()
        print(bold("   5-Phase Protocol Checklist:"))
        print(f"   ☐ Phase 1 (Silence): Check framework noise-floor — run 'holos theory-docs validate'")
        print(f"   ☐ Phase 2 (Self-Acceptance/Red-Team): Articulate the claim + run the red-team")
        print(f"   ☐ Phase 3 (Other-Examination): Check the catalyst against corroborating witnesses")
        print(f"   ☐ Phase 4 (Other-Acceptance): Incorporate witness with a structural wrapper doc")
        print(f"   ☐ Phase 5 (Geometrical-Overview): Articulate position in the framework's graph")
        print()
        print(f"   Resolve with: holos catalyst --resolve {cat_id} --experience \"<what was learned>\"")
        return 0

    if args.list:
        if args.json:
            out({"count": len(catalysts), "catalysts": catalysts}, as_json=True)
            return 0
        print(bold(f"\n📡 Catalyst Log ({len(catalysts)} entries)"))
        if not catalysts:
            print(dim("   (no catalysts recorded)"))
        for c in catalysts:
            status_icon = {"intake": "🟡", "in-progress": "🔵", "resolved": "🟢"}.get(c.get("status", "intake"), "❓")
            print(f"   {status_icon} {c['id']}: {c['description'][:80]}")
            print(f"      Type: {c.get('type','?')} | Status: {c.get('status','?')} | Phase: {c.get('phase',1)}")
        print()
        return 0

    if args.show:
        c = next((c for c in catalysts if c["id"] == args.show), None)
        if not c:
            print(red(f"Catalyst not found: {args.show}"))
            return 1
        if args.json:
            out(c, as_json=True)
            return 0
        print(bold(f"📡 Catalyst {c['id']}"))
        print(f"   Description: {c['description']}")
        print(f"   Type: {c.get('type','?')}")
        print(f"   Source: {c.get('source','?')}")
        print(f"   Status: {c.get('status','?')}")
        print(f"   Phase: {c.get('phase',1)}")
        print(f"   Timestamp: {c.get('timestamp','?')}")
        if c.get("experience"):
            print(f"   Experience: {c['experience']}")
        if c.get("resolved_at"):
            print(f"   Resolved at: {c['resolved_at']}")
        print()
        return 0

    if args.resolve:
        c = next((c for c in catalysts if c["id"] == args.resolve), None)
        if not c:
            print(red(f"Catalyst not found: {args.resolve}"))
            return 1
        c["status"] = "resolved"
        c["phase"] = 5
        c["experience"] = args.experience or "(resolved without experience note)"
        c["resolved_at"] = ts
        with open(catalyst_file, "w") as f:
            _yaml.dump({"catalysts": catalysts}, f, sort_keys=False, default_flow_style=False)
        if args.json:
            out(c, as_json=True)
            return 0
        print(green(f"✓ Catalyst resolved: {args.resolve}"))
        print(f"   Experience: {c['experience'][:100]}")
        print(f"   Resolved at: {ts}")
        print()
        return 0

    # Default: list
    if args.json:
        out({"count": len(catalysts), "catalysts": catalysts}, as_json=True)
        return 0
    print(bold(f"\n📡 Catalyst Log ({len(catalysts)} entries)"))
    if not catalysts:
        print(dim("   (no catalysts recorded)"))
        print(f"\n   Record a catalyst: holos catalyst --intake \"<description>\"")
    for c in catalysts:
        status_icon = {"intake": "🟡", "in-progress": "🔵", "resolved": "🟢"}.get(c.get("status", "intake"), "❓")
        print(f"   {status_icon} {c['id']}: {c['description'][:80]}")
    print()
    return 0


def cmd_optimize(args):
    """Run the 5-phase optimization protocol on a holon or doc.

    Usage:
        holos optimize --doc <relative_path>
        holos optimize --holon <holon_id>
    """
    from lib.theory_docs import TheoryDocRegistry
    reg = TheoryDocRegistry()
    reg.load()

    target = None
    target_type = None

    if args.doc:
        target = reg.get_doc(args.doc)
        target_type = "doc"
    elif args.holon:
        from lib.holon import find_holon_by_id
        target = find_holon_by_id(args.holon)
        target_type = "holon"
    else:
        print(red("Specify --doc <path> or --holon <holon_id>"))
        return 1

    if not target:
        print(red(f"Target not found: {args.doc or args.holon}"))
        return 1

    if args.json:
        out({"target": args.doc or args.holon, "type": target_type, "phases": _run_optimize_phases(target, target_type, reg, quiet=True)}, as_json=True)
        return 0

    print(bold(f"\n⚙️ Running 5-Phase Optimization Protocol"))
    target_name = args.doc or args.holon or (target.relative_path if target_type == "doc" else target.holon_id)
    print(f"   Target: {target_name}")
    print(f"   Type: {target_type}")
    print()

    results = _run_optimize_phases(target, target_type, reg, quiet=False)

    # Summary
    all_pass = all(r["passed"] for r in results)
    if all_pass:
        print(green(f"✅ All 5 phases passed — the {target_type} is optimized."))
    else:
        failed = [r for r in results if not r["passed"]]
        print(yellow(f"⚠️  {len(failed)}/{len(results)} phases need attention:"))
        for r in failed:
            print(f"   Phase {r['phase']} ({r['name']}): {r['issues']}")
    print()
    return 0 if all_pass else 1


def _run_optimize_phases(target, target_type, reg, quiet=False):
    """Run the 5-phase optimization protocol and return results."""
    results = []

    # Phase 1: Silence — check noise-floor (validate the target)
    phase1_issues = []
    if target_type == "doc":
        issues = reg.validate_doc(target)
        phase1_issues = [i for i in issues if i.severity == "error"]
    phase1_passed = len(phase1_issues) == 0
    results.append({"phase": 1, "name": "Silence", "passed": phase1_passed, "issues": f"{len(phase1_issues)} errors" if phase1_issues else "clean"})
    if not quiet:
        icon = "✅" if phase1_passed else "⚠️"
        print(f"   {icon} Phase 1 (Silence): {'noise-floor is low' if phase1_passed else f'{len(phase1_issues)} validation errors found'}")

    # Phase 2: Self-Acceptance — check for un-balanced charges (open joints)
    phase2_issues = []
    if target_type == "doc":
        linked_joints = target.frontmatter.get("linked_joints", [])
        if linked_joints:
            try:
                from lib.open_joints import OpenJointsKanban
                k = OpenJointsKanban()
                k.load()
                for jid in linked_joints:
                    j = k.get_joint(jid)
                    if j and j.is_open:
                        phase2_issues.append(jid)
            except Exception:
                pass
    phase2_passed = len(phase2_issues) == 0
    results.append({"phase": 2, "name": "Self-Acceptance", "passed": phase2_passed, "issues": f"{len(phase2_issues)} open joints: {', '.join(phase2_issues[:3])}" if phase2_issues else "all charges balanced"})
    if not quiet:
        icon = "✅" if phase2_passed else "⚠️"
        print(f"   {icon} Phase 2 (Self-Acceptance): {'all charges balanced' if phase2_passed else f'{len(phase2_issues)} open joints: {', '.join(phase2_issues[:3])}'}")

    # Phase 3: Other-Examination — check witness sources
    phase3_issues = []
    if target_type == "doc":
        witness_sources = target.frontmatter.get("witness_sources", [])
        if not witness_sources and target.realm == "witness":
            phase3_issues.append("witness doc has no witness_sources")
        # Check related_documents exist
        related = target.frontmatter.get("related_documents", [])
        for rel_path in related:
            from pathlib import Path
            doc_dir = target.path.parent
            target_path = (doc_dir / rel_path).resolve()
            if not target_path.exists():
                phase3_issues.append(f"broken link: {rel_path}")
    phase3_passed = len(phase3_issues) == 0
    results.append({"phase": 3, "name": "Other-Examination", "passed": phase3_passed, "issues": f"{len(phase3_issues)} issues" if phase3_issues else "witnesses and links checked"})
    if not quiet:
        icon = "✅" if phase3_passed else "⚠️"
        print(f"   {icon} Phase 3 (Other-Examination): {'witnesses and links checked' if phase3_passed else f'{len(phase3_issues)} issues'}")

    # Phase 4: Other-Acceptance — check cross-references are bidirectional
    phase4_issues = []
    if target_type == "doc":
        # Check if any other doc references this doc
        inbound = 0
        target_id = target.doc_id or target.relative_path
        for d in reg.docs:
            if d.relative_path == target.relative_path:
                continue
            for rel_path in d.frontmatter.get("related_documents", []):
                from pathlib import Path
                doc_dir = d.path.parent
                resolved = (doc_dir / rel_path).resolve()
                if resolved == target.path.resolve():
                    inbound += 1
                    break
        if inbound == 0 and target.synthesis_status in ("canonical", "canonical-hypothesis"):
            phase4_issues.append("no inbound references (canonical docs should be referenced)")
    phase4_passed = len(phase4_issues) == 0
    results.append({"phase": 4, "name": "Other-Acceptance", "passed": phase4_passed, "issues": f"{len(phase4_issues)} issues" if phase4_issues else f"{inbound if target_type == 'doc' else 0} inbound references"})
    if not quiet:
        icon = "✅" if phase4_passed else "⚠️"
        print(f"   {icon} Phase 4 (Other-Acceptance): {'cross-references are bidirectional' if phase4_passed else f'{len(phase4_issues)} issues'}")

    # Phase 5: Geometrical-Overview — check the graph position
    phase5_issues = []
    if target_type == "doc":
        graph = reg.build_graph()
        target_id_graph = target.doc_id or target.relative_path
        inbound_edges = [e for e in graph["edges"] if e["target"] == target_id_graph]
        outbound_edges = [e for e in graph["edges"] if e["source"] == target_id_graph]
        if len(outbound_edges) == 0:
            phase5_issues.append("no outbound edges (isolated node)")
    phase5_passed = len(phase5_issues) == 0
    results.append({"phase": 5, "name": "Geometrical-Overview", "passed": phase5_passed, "issues": f"{len(phase5_issues)} issues" if phase5_issues else f"{len(outbound_edges) if target_type == 'doc' else 0} outbound edges"})
    if not quiet:
        icon = "✅" if phase5_passed else "⚠️"
        print(f"   {icon} Phase 5 (Geometrical-Overview): {'graph position is connected' if phase5_passed else f'{len(phase5_issues)} issues'}")

    return results


# ─── normalize-ids ────────────────────────────────────────────
def cmd_normalize_ids(args):
    """Migrate legacy quadrant-format holon IDs to canonical T-code format."""
    from lib.holon import normalize_all_holon_ids, discover_holons
    changes = normalize_all_holon_ids(dry_run=args.dry_run)
    if not changes:
        print(green("✅ All holon IDs already canonical."))
        return 0
    print(bold(f"\n{'─── ID Normalization Report ───':^60}"))
    for c in changes:
        icon = "🔶" if args.dry_run else "✅"
        print(f"  {icon} {c['old_id']}  →  {c['new_id']}")
    print(green(f"\n  {len(changes)} holon(s) affected."))
    if args.dry_run:
        print(yellow("  Run without --dry-run to apply."))
    return 0


# ─── state-init ───────────────────────────────────────────────
def cmd_state_init(args):
    """Initialize _State_History/ for all holons (idempotent)."""
    from lib import state_machine as sm
    from lib.holon import discover_holons
    holons = list(discover_holons())
    count = 0
    for holon in holons:
        sm.init_state_history(holon.path)
        count += 1
    print(green(f"✅ State history initialized for {count} holons."))
    return 0


# ─── kb-ensure-all ────────────────────────────────────────────
def cmd_kb_ensure_all(args):
    """Ensure every holon has a _kb.yaml (idempotent)."""
    from lib import kb
    from lib.holon import discover_holons
    holons = list(discover_holons())
    created = 0
    existing = 0
    for holon in holons:
        kbf = kb.kb_path(holon.path)
        if kbf.exists():
            existing += 1
        else:
            kb.ensure_kb(holon.path)
            created += 1
    print(green(f"✅ KB files: {existing} existing, {created} created ({existing + created} total holons)."))
    return 0


# ─── Plugin commands ──────────────────────────────────────────
def cmd_plugin_list(args):
    """List all registered framework plugins."""
    registry = get_registry()
    plugins = registry.list_plugins()
    if not plugins:
        print(yellow("No plugins registered."))
        return 0
    print(f"\n{bold('Available Framework Plugins')}")
    print("=" * 60)
    for pid, info in sorted(plugins.items()):
        ver = info.get("version", "?")
        desc = info.get("description", "").strip()
        fields = info.get("provides", {}).get("meta_fields", [])
        layers = info.get("provides", {}).get("synthesis_layers", [])
        print(f"\n  {bold(pid)} (v{ver})")
        if desc:
            print(f"    {desc[:120]}")
        print(f"    Fields: {len(fields)}  |  Synthesis layers: {len(layers)}")
    print()
    return 0


def cmd_plugin_info(args):
    """Show detailed info about a specific plugin."""
    registry = get_registry()
    info = registry.get_plugin(args.plugin_id)
    if not info:
        print(red(f"Plugin '{args.plugin_id}' not found in registry."))
        return 1
    print(f"\n{bold(f'Plugin: {args.plugin_id}')}  (v{info.get('version', '?')})")
    print(f"  Name: {info.get('name', '?')}")
    desc = info.get("description", "").strip()
    if desc:
        print(f"  Description: {desc}")
    print(f"  Requires Core: {info.get('requires_core', '>=1.0.0')}")
    provides = info.get("provides") or {}
    fields = provides.get("meta_fields", [])
    if fields:
        print(f"\n  {bold('Meta Fields Provided:')}")
        for f in fields:
            print(f"    - {f}")
    layers = provides.get("synthesis_layers", [])
    if layers:
        print(f"\n  {bold('Synthesis Layers Provided:')}")
        for l in layers:
            print(f"    - {l}")
    schema_name = provides.get("meta_schema")
    if schema_name:
        print(f"\n  Schema file: {schema_name}")
    print()
    return 0


def cmd_plugin_enable(args):
    """Enable a plugin on a holon."""
    from lib.holon import find_holon_by_id, load_meta, write_meta
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"Holon '{args.holon_id}' not found."))
        return 1
    registry = get_registry()
    if not registry.plugin_exists(args.plugin_id):
        print(red(f"Plugin '{args.plugin_id}' is not registered. Run 'holos plugin list'."))
        return 1
    meta = load_meta(holon.path)
    enabled: list = meta.get("framework_plugins") or ["integral"]
    if enabled == ["integral"] and args.plugin_id != "integral":
        enabled = ["integral"]
    if args.plugin_id in enabled:
        print(yellow(f"Plugin '{args.plugin_id}' already enabled on {args.holon_id}."))
        return 0
    enabled.append(args.plugin_id)
    meta["framework_plugins"] = enabled
    write_meta(holon.path, meta)
    print(green(f"✅ Plugin '{args.plugin_id}' enabled on {args.holon_id}."))
    return 0


def cmd_plugin_disable(args):
    """Disable a plugin on a holon."""
    from lib.holon import find_holon_by_id, load_meta, write_meta
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"Holon '{args.holon_id}' not found."))
        return 1
    meta = load_meta(holon.path)
    enabled: list = meta.get("framework_plugins") or ["integral"]
    if args.plugin_id not in enabled:
        print(yellow(f"Plugin '{args.plugin_id}' not enabled on {args.holon_id}."))
        return 0
    enabled = [p for p in enabled if p != args.plugin_id]
    if not enabled:
        enabled = ["integral"]
    meta["framework_plugins"] = enabled
    write_meta(holon.path, meta)
    print(green(f"✅ Plugin '{args.plugin_id}' disabled on {args.holon_id}."))
    return 0


# ─── vault command ─────────────────────────────────────────────
def cmd_vault_init(args):
    """Initialize a clean vault with the full primordial ontological chain."""
    dry_run = args.dry_run or False
    label = "DRY-RUN" if dry_run else "CREATED"
    
    results = va.init_full_vault(dry_run=dry_run)
    
    for section_name, section_results in results.items():
        errors = [r for r in section_results if r.get("status") == "error"]
        created = [r for r in section_results if r.get("status") not in ("error", "skipped")]
        skipped = [r for r in section_results if r.get("status") == "skipped"]
        
        if created:
            print(green(f"✅ {label} — {len(created)} {section_name} holons:"))
            for r in created:
                hid = r.get("holon_id", "?")
                print(f"   {bold(r['slug'])}: {r['name']} ({hid})")
        if skipped:
            print(yellow(f"⏭️  Skipped {len(skipped)} existing {section_name} holons"))
        if errors:
            print(red(f"❌ {len(errors)} errors in {section_name}:"))
            for r in errors:
                print(f"   {bold(r['slug'])}: {r.get('error', 'unknown error')}")
    
    total_errors = sum(len([r for r in section if r.get("status") == "error"]) for section in results.values())
    return 1 if total_errors else 0


# ─── scaffold position command ────────────────────────────────
def cmd_scaffold_position(args):
    """Scaffold a holon at a specific ontological position."""
    pos = onto.OntologicalPosition(
        tetra_coordinates={"UL": args.ul, "UR": args.ur, "LL": args.ll, "LR": args.lr},
        octave_id=args.octave_id,
        octave_level=args.octave_level,
    )

    result = hr.scaffold_at(
        pos,
        name=args.name,
        slug=args.slug,
        parent_id=args.parent,
        holon_type=args.holon_type,
        type_code=args.type_code,
        dry_run=args.dry_run,
    )

    label = "DRY-RUN" if args.dry_run else "CREATED"
    if result["status"] == "error":
        print(red(f"❌ Error: {result.get('error')}"))
        return 1
    print(green(f"✅ {label} {bold(result['slug'])}"))
    print(f"   Name: {result['name']}")
    print(f"   ID:   {result.get('holon_id', '?')}")
    print(f"   Pos:  {pos.as_label()}")
    print(f"   Path: {result.get('path', '?')}")
    return 0


# ─── scaffold octave command ──────────────────────────────────
def cmd_scaffold_octave(args):
    """Scaffold octave sub-levels for a primordial realm."""
    repo_root = find_repo_root()
    octave = args.octave
    dry_run = args.dry_run

    if octave == "list":
        octaves = osf.list_octaves()
        print(cyan(f"Registered octaves ({len(octaves)}):"))
        for o in octaves:
            print(f"  {bold(o['name'])} — {o['densities']} densities, {o['sub_densities']} sub-densities, {o['level_positions']} positions, realm={o['realm']}")
        return 0

    available = list(osf.OCTAVE_DEFS.keys())
    if octave not in available and octave != "all":
        print(red(f"Unknown octave: '{octave}'. Choose from: {available + ['all']}"))
        return 1

    if octave == "all":
        results = osf.scaffold_all_octaves(repo_root, dry_run)
    else:
        results = osf.scaffold_octave(octave, repo_root, dry_run)

    label = "DRY-RUN" if dry_run else "CREATED"
    errors = [r for r in results if r["status"] == "error"]
    created = [r for r in results if r["status"] != "error"]

    if created:
        print(green(f"✅ {label} — {len(created)} holons:"))
        for r in created:
            print(f"   {bold(r['slug'])}: {r['name']} ({r.get('holon_id', '?')})")

    if errors:
        print(red(f"❌ {len(errors)} errors:"))
        for r in errors:
            print(f"   {bold(r['slug'])}: {r.get('error', 'unknown error')}")

    return 1 if errors else 0


def cmd_introspect(args):
    """Show complete archetype state for a holon (reads all *_state.yaml files)."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    from lib.holon import discover_archetype_states, load_archetype_state

    roles = discover_archetype_states(holon.path)
    if not roles:
        print(yellow(f"⚠️  No archetype state files for {args.holon_id}"))
        print(dim("   Run: holos archetype create {args.holon_id}"))
        return 0

    if args.json:
        states = {}
        for r in roles:
            s = load_archetype_state(holon.path, r)
            if s:
                from dataclasses import asdict
                states[r] = asdict(s)
        out(states, as_json=True)
        return 0

    print(bold(f"\nArchetype State — {holon.name} ({holon.holon_id})\n"))
    print(f"  State files found: {len(roles)}/8\n")

    for r in roles:
        s = load_archetype_state(holon.path, r)
        if not s:
            continue
        label = arch.ARCHETYPE_LABELS.get(r, r)
        print(bold(f"  {label} ({s.role})"))
        print(f"    Polarity:   {s.polarity}")
        print(f"    Dimension:  {s.dimension}")
        print(f"    State:      {s.state}")
        drives = s.drives or {}
        d_parts = []
        for k in ("eros", "agape", "agency", "communion"):
            v = drives.get(k, 0.5)
            d_parts.append(f"{k}={v:.1f}")
        print(f"    Drives:     {', '.join(d_parts)}")
        shadows = s.shadows or {}
        if shadows:
            sf = shadows.get("submergent_fractures", [])
            eh = shadows.get("emergent_horizon", [])
            print(f"    Shadows:    {len(sf)} fractures, {len(eh)} horizon")
        currencies = s.currencies or {}
        if currencies:
            print(f"    Currencies: {list(currencies.keys())}")
        boundaries = s.boundaries or {}
        if boundaries:
            print(f"    Boundaries: H={boundaries.get('horizontal', 1.0)} V={boundaries.get('vertical', 1.0)}")
        print()

    return 0


# ─── flow ──────────────────────────────────────────────────────
def cmd_flow(args):
    """Trace currency flows through the holon (Matrix->Potentiator, Significator->Great Way)."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    from lib.holon import discover_archetype_states, load_archetype_state

    roles = discover_archetype_states(holon.path)
    if not roles:
        print(yellow(f"⚠️  No archetype state files for {args.holon_id}"))
        return 0

    # Load all states
    states = {}
    for r in roles:
        s = load_archetype_state(holon.path, r)
        if s:
            states[r] = s

    if args.json:
        flows = _compute_flows(states)
        out(flows, as_json=True)
        return 0

    print(bold(f"\nCurrency Flows — {holon.name} ({holon.holon_id})\n"))

    # Lesser Cycle: Matrix → Potentiator → Catalyst → Experience
    print(bold("  Lesser Cycle (Interior Catalyst Processing)"))
    print(f"  {'─' * 50}")

    m = states.get("matrix")
    p = states.get("potentiator")
    c = states.get("catalyst")
    e = states.get("experience")

    if m and p:
        print(f"  Matrix ({m.state}) → Potentiator ({p.state})")
        # Compute gradient
        _STATE_MAP = {"undetermined": 50, "hijacked": 10, "conditioned": 25,
                      "clarified": 75, "blocked": 15, "partial": 50,
                      "open": 90, "dissolved": 95}
        mv = _STATE_MAP.get(m.state, 50)
        pv = _STATE_MAP.get(p.state, 50)
        grad = abs(pv - mv) / (pv + mv + 1e-6)
        bar_len = int(grad * 40)
        bar = "█" * bar_len + "░" * (40 - bar_len)
        print(f"    Gradient ∇Ψ: {bar} {grad:.3f}")

    if c:
        print(f"  Catalyst ingestion: {c.state}")
    if e:
        print(f"  Experience output:  {e.state}")

    print()

    # Greater Cycle: Significator → Transformation → Great Way → Choice
    print(bold("  Greater Cycle (Exterior Structural Response)"))
    print(f"  {'─' * 50}")

    sig = states.get("significator")
    trans = states.get("transformation")
    gw = states.get("great_way")
    ch = states.get("choice")

    if sig:
        print(f"  Significator (persistent self): {sig.state}")
    if trans:
        print(f"  Transformation (frame-change):  {trans.state}")
    if gw:
        print(f"  Great Way (structural outcome): {gw.state}")
    if ch:
        print(f"  Choice (action selection):      {ch.state}")

    # Show currency summary
    flows = _compute_flows(states)
    if flows.get("flows"):
        print()
        print(bold("  Active Currencies"))
        print(f"  {'─' * 50}")
        for flow_name, flow_info in flows["flows"].items():
            print(f"  {flow_name}: {flow_info}")

    return 0


def _compute_flows(states: dict) -> dict:
    """Compute currency flow data from archetype states."""
    flows = {}

    # Lesser cycle flow
    m = states.get("matrix")
    p = states.get("potentiator")
    if m and p:
        m_currencies = m.currencies or {}
        p_currencies = p.currencies or {}
        flows["lesser_cycle"] = {
            "matrix_outflow": m_currencies.get("outflow", []),
            "potentiator_inflow": p_currencies.get("inflow", []),
            "matrix_state": m.state,
            "potentiator_state": p.state,
        }

    # Greater cycle flow
    sig = states.get("significator")
    gw = states.get("great_way")
    if sig and gw:
        sig_currencies = sig.currencies or {}
        gw_currencies = gw.currencies or {}
        flows["greater_cycle"] = {
            "significator_outflow": sig_currencies.get("outflow", []),
            "great_way_inflow": gw_currencies.get("inflow", []),
            "significator_state": sig.state,
            "great_way_state": gw.state,
        }

    return {"flows": flows}


# ─── topography ────────────────────────────────────────────────
def cmd_topography(args):
    """Show topographic position (actualized/potentiated ratio)."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    from lib.attractor import compute_topographic_position, compute_actualized_potentiated_ratio

    topo = compute_topographic_position(holon.path)
    ratio = compute_actualized_potentiated_ratio(holon.path)

    if args.json:
        out({"topographic_position": topo, "actualized_potentiated_ratio": ratio}, as_json=True)
        return 0

    print(bold(f"\nTopographic Position — {holon.name} ({holon.holon_id})\n"))
    print(f"  Matrix state:      {topo['matrix_state']}")
    print(f"  Potentiator state: {topo['potentiator_state']}")
    print(f"  Gradient ∇Ψ:       {topo['gradient']:.4f}")
    print(f"  Topographic label: {bold(topo['topographic_label'])}")
    print()
    print(bold("  Actualized / Potentiated Ratio"))
    print(f"  {'─' * 50}")
    print(f"  Actualized:  {ratio['actualized']:.1f}")
    print(f"  Potentiated: {ratio['potentiated']:.1f}")
    print(f"  Ratio:       {ratio['ratio']:.4f}")
    print(f"  Total:       {ratio['total']:.1f}")

    # Visual bar
    total = ratio["total"] or 1
    act_bar_len = int((ratio["actualized"] / total) * 40)
    pot_bar_len = 40 - act_bar_len
    act_bar = "█" * act_bar_len
    pot_bar = "░" * pot_bar_len
    print(f"\n  {act_bar}{pot_bar}")
    print(f"  {'actualized':^20s}{'potentiated':^20s}")

    return 0


# ─── harmonize ─────────────────────────────────────────────────
def cmd_harmonize(args):
    """Check drive balance and shadow conditions across all archetypes."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    from lib.holon import discover_archetype_states, load_archetype_state, compute_drives_from_reservoirs

    roles = discover_archetype_states(holon.path)
    if not roles:
        print(yellow(f"⚠️  No archetype state files for {args.holon_id}"))
        return 0

    # Load all states
    states = {}
    for r in roles:
        s = load_archetype_state(holon.path, r)
        if s:
            states[r] = s

    if args.json:
        result = _compute_harmonize(states)
        out(result, as_json=True)
        return 0

    print(bold(f"\nHarmonize — {holon.name} ({holon.holon_id})\n"))

    # Compute drives from Matrix and Potentiator
    m = states.get("matrix")
    p = states.get("potentiator")
    drives = {}
    if m and p:
        drives = compute_drives_from_reservoirs(m, p)
        print(bold("  Canonical Drive Scores (from reservoirs)"))
        print(f"  {'─' * 50}")
        for k in ("eros", "agape", "agency", "communion"):
            v = drives.get(k, 0.0)
            bar_len = int(v * 0.4)
            bar = "█" * bar_len + "░" * (40 - bar_len)
            print(f"    {k:12s}: {bar} {v:.1f}/100")
        print()

    # Drive balance check
    print(bold("  Drive Balance"))
    print(f"  {'─' * 50}")
    if m and p:
        erosion = abs(drives.get("eros", 50) - 50)
        agape_balance = abs(drives.get("agape", 50) - 50)
        agency_balance = abs(drives.get("agency", 50) - 50)
        communion_balance = abs(drives.get("communion", 50) - 50)
        max_imbalance = max(erosion, agape_balance, agency_balance, communion_balance)

        if max_imbalance < 15:
            status = green("✓ Balanced")
        elif max_imbalance < 30:
            status = yellow("⚠ Moderate imbalance")
        else:
            status = red("✗ Significant imbalance")
        print(f"  Overall balance: {status} (max deviation: {max_imbalance:.1f})")
    else:
        print(dim("  Cannot compute — missing matrix or potentiator state"))
    print()

    # Shadow conditions
    print(bold("  Shadow Conditions"))
    print(f"  {'─' * 50}")
    total_shadows = 0
    total_fractures = 0
    total_horizon = 0
    for r_name, s in states.items():
        shadows = s.shadows or {}
        fractures = shadows.get("submergent_fractures", [])
        horizon = shadows.get("emergent_horizon", [])
        total_fractures += len(fractures)
        total_horizon += len(horizon)
        total_shadows += len(fractures) + len(horizon)

    print(f"  Total shadow elements: {total_shadows}")
    print(f"    Submergent fractures: {total_fractures}")
    print(f"    Emergent horizon:     {total_horizon}")

    if total_shadows == 0:
        print(dim("    No shadow data recorded yet"))
    elif total_fractures > total_horizon * 2:
        print(yellow("    ⚠ High fracture/horizon ratio — shadow integration needed"))
    elif total_fractures < 2:
        print(green("    ✓ Low fracture count — relatively integrated"))
    print()

    # State distribution
    print(bold("  State Distribution"))
    print(f"  {'─' * 50}")
    state_counts = {}
    for r_name, s in states.items():
        st = s.state or "undetermined"
        state_counts[st] = state_counts.get(st, 0) + 1
    for st, count in sorted(state_counts.items()):
        print(f"    {st:20s}: {count}")

    return 0


def _compute_harmonize(states: dict) -> dict:
    """Compute harmonize data from archetype states."""
    from lib.holon import compute_drives_from_reservoirs

    result = {"drives": {}, "balance": {}, "shadows": {}, "states": {}}

    m = states.get("matrix")
    p = states.get("potentiator")
    if m and p:
        drives = compute_drives_from_reservoirs(m, p)
        result["drives"] = drives

        # Balance
        max_dev = max(abs(v - 50) for v in drives.values())
        result["balance"] = {
            "max_deviation": round(max_dev, 1),
            "balanced": max_dev < 15,
        }

    # Shadows
    total_fractures = 0
    total_horizon = 0
    for s in states.values():
        shadows = s.shadows or {}
        total_fractures += len(shadows.get("submergent_fractures", []))
        total_horizon += len(shadows.get("emergent_horizon", []))
    result["shadows"] = {
        "total_fractures": total_fractures,
        "total_horizon": total_horizon,
    }

    # States
    for r_name, s in states.items():
        result["states"][r_name] = s.state

    return result


# ─── INSTRUMENT commands ────────────────────────────────────────────────

# ─── shadows ────────────────────────────────────────────────────────────
def cmd_shadows(args):
    """Analyze shadow conditions across all archetype states for a holon."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    result = lens.analyze_shadows(holon.path)

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\nShadow Analysis — {holon.name} ({holon.holon_id})\n"))

    archetypes = result.get("archetypes", {})
    if not archetypes:
        print(dim("  No archetype state files found"))
        return 0

    for name, data in archetypes.items():
        label = arch.ARCHETYPE_LABELS.get(name, name)
        scores = data.get("scores", {})
        active = data.get("active_shadows", [])
        intensity = data.get("intensity", 0)

        # Visual intensity bar
        bar_len = int(intensity * 40)
        bar = "█" * bar_len + "░" * (40 - bar_len)

        status_color = green if intensity < 0.2 else (yellow if intensity < 0.5 else red)
        status_label = "clean" if intensity < 0.1 else (
            "mild" if intensity < 0.3 else (
            "moderate" if intensity < 0.6 else "heavy"))

        print(bold(f"  {label} ({data.get('role', name)})"))
        print(f"    State:      {data.get('state', '?')}")
        print(f"    Intensity:  {bar} {intensity:.2f} — {status_color(status_label)}")
        print(f"    Fractures:  {data.get('fracture_count', 0)}  |  Horizon: {data.get('horizon_count', 0)}")

        if scores:
            print(f"    Dark  Add:  {scores.get('dark_addiction', 0):.2f}   "
                  f"Allergy: {scores.get('dark_allergy', 0):.2f}")
            print(f"    Gold  Add:  {scores.get('golden_addiction', 0):.2f}   "
                  f"Allergy: {scores.get('golden_allergy', 0):.2f}")

        if active:
            print(f"    Active:     {', '.join(active)}")
        print()

    composite = result.get("composite", {})
    ci = composite.get("intensity", 0)
    status = composite.get("integration_status", "?")
    total_active = composite.get("total_active_shadows", 0)

    print(bold(f"  Composite Shadow Intensity: {ci:.3f}"))
    print(f"  Integration Status:         {bold(status)}")
    print(f"  Total Active Shadows:       {total_active}")

    return 0


# ─── evolution ──────────────────────────────────────────────────────────
def cmd_evolution(args):
    """Show evolutionary trajectory (Pz, G_z, direction, transitions)."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    result = lens.evolution_trajectory(holon.path)

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\nEvolutionary Trajectory — {holon.name} ({holon.holon_id})\n"))

    direction = result.get("direction", "?")
    polarity = result.get("polarity", "?")
    gz = result.get("G_z", 0)
    pz = result.get("P_z", 0)
    gradient = result.get("gradient_psi", 0)
    total = result.get("total_health", 0)
    suggestion = result.get("suggestion", "")
    octave = result.get("octave_id", "?")
    level = result.get("octave_level", 0)

    print(bold("  Metrics"))
    print(f"  {'─' * 50}")
    print(f"  G_z (Goldilocks Coherence):  {gz:.2f}")
    print(f"  P_z (Transcendental Tension): {pz:.2f}")
    print(f"  Total Health (G_z × P_z):     {total:.2f}")
    print(f"  Gradient ∇Ψ:                  {gradient:.4f}")
    print()

    print(bold("  Position"))
    print(f"  {'─' * 50}")
    print(f"  Octave:     {octave}")
    print(f"  Level:      {level}")
    print()

    # Direction with arrow
    dir_arrows = {
        "evolving": green("↑ EVOLVING"),
        "consolidating": yellow("→ CONSOLIDATING"),
        "equilibrium": cyan("≡ EQUILIBRIUM"),
    }
    print(bold("  Direction"))
    print(f"  {'─' * 50}")
    print(f"  Current:    {dir_arrows.get(direction, direction)}")
    print(f"  Polarity:   {polarity}")
    print()

    print(bold("  Recommendation"))
    print(f"  {'─' * 50}")
    print(f"  {suggestion}")
    print()

    # Visual health gauge
    gz_bar = int(gz / 100 * 20)
    pz_bar = int(pz / 100 * 20)
    print(f"  G_z: {'█' * gz_bar}{'░' * (20 - gz_bar)} {gz:.0f}/100")
    print(f"  P_z: {'█' * pz_bar}{'░' * (20 - pz_bar)} {pz:.0f}/100")

    return 0


# ─── octave ─────────────────────────────────────────────────────────────
def cmd_octave(args):
    """Show dimensional position in the 7^n × 4 holarchical tree."""
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Not found: {args.holon_id}"))
        return 1

    result = lens.octave_position(holon.path)

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\nOctave Position — {holon.name} ({holon.holon_id})\n"))
    print(f"  Octave:           {result.get('octave_id', '?')}")
    print(f"  Octave Level:     {result.get('octave_level', 0)}")
    print(f"  Density:          {result.get('density_number', 0)} — {result.get('density_name', '?')}")
    print(f"  Sub-Density:      {result.get('sub_density_number', 0)} — {result.get('sub_density_name', '?')}")
    print(f"  Quadrant:         {result.get('quadrant', '—')}")
    print()
    print(bold("  Holarchical Path"))
    print(f"  {'─' * 50}")
    print(f"  {result.get('tree_path', 'unpositioned')}")
    print()
    print(f"  Position in octave: {result.get('position_index', 0)} / {result.get('total_positions_in_octave', 196)}")

    return 0


# ─── compare ────────────────────────────────────────────────────────────
def cmd_compare(args):
    """Compare two holons by archetype states, drives, and shadow conditions."""
    result = lens.compare_holons(args.id1, args.id2)

    if args.json:
        out(result, as_json=True)
        return 0

    if "error" in result:
        print(red(f"❌ {result['error']}"))
        return 1

    ids = result.get("holons", [])
    print(bold(f"\nHolon Comparison — {ids[0]} vs {ids[1]}\n"))

    # Drive differences
    print(bold("  Drive Differences"))
    print(f"  {'─' * 50}")
    for key, diff in result.get("drive_differences", {}).items():
        d = diff.get("difference", 0)
        arrow = green(f"+{d:.1f}") if d > 0 else (red(f"{d:.1f}") if d < 0 else cyan("0.0"))
        print(f"    {key:12s}: {ids[0]}={diff.get(ids[0], 0):6.1f}  "
              f"{ids[1]}={diff.get(ids[1], 0):6.1f}  Δ={arrow}")
    print()

    # Shadow differences
    print(bold("  Shadow Differences"))
    print(f"  {'─' * 50}")
    sd = result.get("shadow_differences", {})
    int_diff = sd.get("intensity", {})
    print(f"    Intensity:   {ids[0]}={int_diff.get(ids[0], 0):.3f}  "
          f"{ids[1]}={int_diff.get(ids[1], 0):.3f}")
    ac = sd.get("active_count", {})
    print(f"    Active:      {ids[0]}={ac.get(ids[0], 0)}  {ids[1]}={ac.get(ids[1], 0)}")
    print()

    # State distributions
    print(bold("  State Distributions"))
    print(f"  {'─' * 50}")
    for hid, dist in result.get("state_distributions", {}).items():
        print(f"    {hid}: {dist}")
    print()

    # Structural differences
    print(bold("  Structural Differences"))
    print(f"  {'─' * 50}")
    struct = result.get("structural_differences", {})
    only_first = struct.get("only_in_first", [])
    only_second = struct.get("only_in_second", [])
    if only_first:
        print(f"    Only in {ids[0]}: {', '.join(only_first)}")
    if only_second:
        print(f"    Only in {ids[1]}: {', '.join(only_second)}")
    if not only_first and not only_second:
        print(green("    ✓ Same archetype set"))
    print()

    return 0


# ─── domain-synth ────────────────────────────────────────────────────────
def cmd_domain_synth(args):
    """Synthesize metrics across all holons under a directory."""
    domain_path = Path(args.path)
    if not domain_path.is_absolute():
        # Try relative to repo root
        root = find_repo_root()
        domain_path = root / args.path if not domain_path.exists() else domain_path

    result = lens.synthesize_domain(domain_path)

    if args.json:
        out(result, as_json=True)
        return 0

    if "error" in result:
        print(red(f"❌ {result['error']}"))
        return 1

    count = result.get("holon_count", 0)
    print(bold(f"\nDomain Synthesis — {domain_path.name} ({count} holons)\n"))

    if count == 0:
        print(dim("  No holons found under this path"))
        return 0

    holon_names = result.get("holon_names", [])
    print(bold("  Holons"))
    print(f"  {'─' * 50}")
    for name in holon_names:
        print(f"    • {name}")
    print()

    # Average drives
    print(bold("  Average Drives"))
    print(f"  {'─' * 50}")
    avg = result.get("avg_drives", {})
    for key in ("eros", "agape", "agency", "communion"):
        v = avg.get(key, 0)
        bar_len = int(v / 100 * 40)
        bar = "█" * bar_len + "░" * (40 - bar_len)
        print(f"    {key:12s}: {bar} {v:.1f}")
    print()

    # Shadows
    print(bold("  Aggregate Shadows"))
    print(f"  {'─' * 50}")
    agg = result.get("aggregate_shadows", {})
    print(f"    Fractures:  {agg.get('total_fractures', 0)}")
    print(f"    Horizon:    {agg.get('total_horizon', 0)}")
    print()

    # Integration summary
    print(bold("  Integration Status"))
    print(f"  {'─' * 50}")
    for status, cnt in result.get("integration_summary", {}).items():
        print(f"    {status:20s}: {cnt}")
    print()

    # Patterns
    patterns = result.get("patterns", [])
    if patterns:
        print(bold("  Patterns Detected"))
        print(f"  {'─' * 50}")
        for p in patterns:
            print(f"    • {p.get('type', '?')}: {p.get('value', p.get('description', ''))}")
        print()

    # Anomalies
    anomalies = result.get("anomalies", [])
    if anomalies:
        print(bold("  Anomalies"))
        print(f"  {'─' * 50}")
        for a in anomalies:
            flag = red("▲ HIGH") if a["type"] == "high" else yellow("▼ LOW")
            print(f"    {a.get('holon', '?'):30s}  {a.get('metric', '?'):20s}  "
                  f"{a.get('value', 0):.2f}  {flag}")
        print()

    return 0


# ─── lens (master command) ──────────────────────────────────────────────
def cmd_comp_lens(args):
    """Complete holonic analysis: archetypes, drives, shadows, evolution, position."""
    result = lens.apply_lens(args.holon_id)

    if args.json:
        out(result, as_json=True)
        return 0

    if "error" in result:
        print(red(f"❌ {result['error']}"))
        return 1

    print(bold(f"\n{'═' * 60}"))
    print(bold(f"  HOLOS LENS — {result.get('holon_name', '?')} ({result.get('holon_id', '?')})"))
    print(bold(f"{'═' * 60}\n"))

    health = result.get("health_rating", "?")
    health_colors = {
        "thriving": green("✦ THRIVING"),
        "healthy": green("✓ HEALTHY"),
        "developing": yellow("↓ DEVELOPING"),
        "shadow_heavy": red("⚠ SHADOW HEAVY"),
        "depleted": red("✗ DEPLETED"),
    }
    print(bold(f"  Health Rating: {health_colors.get(health, health)}\n"))

    # Metrics
    metrics = result.get("metrics", {})
    gz = metrics.get("G_z", 0) or 0
    pz = metrics.get("P_z", 0) or 0
    total = metrics.get("total_health", 0) or 0
    gradient = metrics.get("gradient_psi", 0) or 0

    print(bold("  Core Metrics"))
    print(f"  {'─' * 56}")
    print(f"    G_z (Goldilocks Coherence):  {gz:.2f}")
    print(f"    P_z (Transcendental Tension): {pz:.2f}")
    print(f"    Total Health (G_z × P_z):     {total:.2f}")
    print(f"    Gradient ∇Ψ:                  {gradient:.4f}")
    print()

    # Drives
    drives = result.get("drives", {})
    if drives:
        print(bold("  Canonical Drives"))
        print(f"  {'─' * 56}")
        for k in ("eros", "agape", "agency", "communion"):
            v = drives.get(k, 0)
            bar_len = int(v / 100 * 30)
            bar = "█" * bar_len + "░" * (30 - bar_len)
            print(f"    {k:12s}: {bar} {v:.1f}/100")
        print()

    # Shadows
    shadows = result.get("shadows", {})
    composite = shadows.get("composite", {})
    print(bold("  Shadow Conditions"))
    print(f"  {'─' * 56}")
    ci = composite.get("intensity", 0)
    int_status = composite.get("integration_status", "?")
    total_active = composite.get("total_active_shadows", 0)
    print(f"    Composite Intensity: {ci:.3f}")
    print(f"    Integration Status:  {bold(int_status)}")
    print(f"    Active Shadows:      {total_active}")

    # Per-archetype shadow summary
    arch_shadows = shadows.get("archetypes", {})
    if arch_shadows:
        print(f"    {'Archetype':16s} {'Intensity':>10s} {'Active':>8s}")
        for name, data in arch_shadows.items():
            label = arch.ARCHETYPE_LABELS.get(name, name)[:15]
            print(f"    {label:16s} {data.get('intensity', 0):10.3f} "
                  f"{len(data.get('active_shadows', [])):8d}")
    print()

    # Evolution
    evo = result.get("evolution", {})
    direction = evo.get("direction", "?")
    polarity = evo.get("polarity", "?")
    suggestion = evo.get("suggestion", "")
    print(bold("  Evolutionary Direction"))
    print(f"  {'─' * 56}")
    print(f"    Direction:   {direction}")
    print(f"    Polarity:    {polarity}")
    print(f"    Suggestion:  {suggestion}")
    print()

    # Position
    pos = result.get("position", {})
    print(bold("  Dimensional Position"))
    print(f"  {'─' * 56}")
    print(f"    Octave:      {pos.get('octave_id', '?')}")
    print(f"    Density:     {pos.get('density_number', 0)} — {pos.get('density_name', '?')}")
    print(f"    Sub-Density: {pos.get('sub_density_number', 0)} — {pos.get('sub_density_name', '?')}")
    print(f"    Quadrant:    {pos.get('quadrant', '—')}")
    print(f"    Tree Path:   {pos.get('tree_path', 'unpositioned')}")
    print()

    # Archetype states summary
    archetypes = result.get("archetypes", {})
    if archetypes:
        print(bold(f"  Archetype States ({len(archetypes)}/8)"))
        print(f"  {'─' * 56}")
        for name, data in archetypes.items():
            label = arch.ARCHETYPE_LABELS.get(name, name)[:15]
            state = data.get("state", "?")
            pol = data.get("polarity", "?")
            dim = data.get("dimension", "?")
            print(f"    {label:16s}  {state:14s}  {pol:10s}  {dim}")
        print()

    print(f"{'═' * 60}")

    return 0


# ══════════════════════════════════════════════════════════════════
# NEW: Topological Risk & Dimension Scaling CLI commands
# ══════════════════════════════════════════════════════════════════

import numpy as _np


def _build_holon_graph_for_holon(holon_id, max_hops=2):
    """Build an undirected NetworkX graph centered on a holon for spectral analysis.

    Discovers all holons in the KB, extracts parent/semantic edges, and
    builds a local subgraph within max_hops of the target holon.
    Returns (G, holon_ids, edges_list).
    """
    import networkx as nx

    holon = find_holon_by_id(holon_id)
    if not holon:
        return None, None, None

    # Use the existing graph builder
    DG = hgraph.build_holonic_graph()

    # Convert to undirected for spectral analysis
    G = DG.to_undirected()

    # Extract local subgraph within max_hops
    if holon_id not in G:
        return None, None, None

    # BFS to find nodes within max_hops
    neighbors = {holon_id}
    frontier = {holon_id}
    for _ in range(max_hops):
        next_frontier = set()
        for n in frontier:
            for nb in G.neighbors(n):
                if nb not in neighbors:
                    next_frontier.add(nb)
        neighbors |= next_frontier
        frontier = next_frontier

    # If the local subgraph is too small (<3 nodes), use the full graph
    if len(neighbors) < 3:
        nodes = list(G.nodes())
        edges = [(u, v, G[u][v].get("weight", 1.0)) for u, v in G.edges()]
    else:
        nodes = list(neighbors)
        edges = [(u, v, G[u][v].get("weight", 1.0)) for u, v in G.edges() if u in neighbors and v in neighbors]

    return nodes, edges, holon


# ─── risk ──────────────────────────────────────────────────────
def cmd_risk(args):
    """Topological risk analysis: OCI, BVI, Kirchhoff, SRI, SRC metrics."""
    import numpy as np

    holon_id = args.holon_id
    nodes, edges, holon = _build_holon_graph_for_holon(holon_id)
    if nodes is None:
        print(red(f"❌ Cannot build graph for: {holon_id}"))
        return 1

    G = trisk.build_holon_graph(nodes, edges)
    n = G.number_of_nodes()
    m = G.number_of_edges()

    if n < 2:
        print(yellow(f"⚠️  Graph too small for spectral analysis ({n} nodes, {m} edges)"))
        return 0

    oci = trisk.compute_oci(G)
    bvi = trisk.compute_bvi(G)
    kirchhoff = trisk.compute_kirchhoff_index(G)
    sri = trisk.compute_sri(G)
    src = trisk.compute_src(G)
    fiedler_val = trisk.compute_fiedler_value(G)
    turing = trisk.turing_threshold(G)
    heatmap = trisk.compute_risk_heatmap(G, nodes)

    result = {
        "holon_id": holon_id,
        "graph": {"nodes": n, "edges": m},
        "oci": oci,
        "bvi": bvi,
        "kirchhoff_index": kirchhoff,
        "sri": sri,
        "src": src,
        "fiedler_value": fiedler_val,
        "turing_threshold": turing,
        "heatmap": heatmap,
    }

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\n{'═' * 60}"))
    print(bold(f"  TOPOLOGICAL RISK — {holon_id}"))
    print(bold(f"{'═' * 60}\n"))

    print(bold("  Graph Structure"))
    print(f"  {'─' * 56}")
    print(f"    Nodes: {n}    Edges: {m}")
    print()

    # OCI status
    if oci < 0.05:
        oci_status = red("CRITICAL")
    elif oci < 0.15:
        oci_status = yellow("WARNING")
    else:
        oci_status = green("HEALTHY")

    print(bold("  Spectral Indices"))
    print(f"  {'─' * 56}")
    print(f"    OCI (Cohesion Index):      {oci:.4f}  [{oci_status}]")
    print(f"    Fiedler Value (λ₂):        {fiedler_val:.4f}")
    print(f"    Kirchhoff Index:           {kirchhoff:.2f}")
    print(f"    SRI (Resilience Index):    {sri:.4f}")
    print(f"    Turing Threshold (βc):     {turing:.4f}")
    print()

    # BVI per node
    print(bold("  Bridge Vulnerability Index"))
    print(f"  {'─' * 56}")
    bvi_sorted = sorted(bvi.items(), key=lambda x: x[1], reverse=True)
    for node, val in bvi_sorted[:10]:
        flag = red(" ⚠ BRIDGE") if val > 0.7 else ""
        print(f"    {node:30s}  {val:.4f}{flag}")
    print()

    # SRC per node
    print(bold("  Spectral Risk Centrality"))
    print(f"  {'─' * 56}")
    src_sorted = sorted(src.items(), key=lambda x: x[1], reverse=True)
    for node, val in src_sorted[:10]:
        print(f"    {node:30s}  {val:.4f}")
    print()

    # Risk heatmap
    print(bold("  Risk Heatmap (Top 10)"))
    print(f"  {'─' * 56}")
    heat_sorted = sorted(heatmap.items(), key=lambda x: x[1].get("combined", 0), reverse=True)
    for node, hdata in heat_sorted[:10]:
        combined = hdata.get("combined", 0)
        if combined > 0.7:
            color_fn = red
        elif combined > 0.4:
            color_fn = yellow
        else:
            color_fn = green
        print(f"    {node:30s}  {color_fn(f'{combined:.3f}')}  (src={hdata.get('src', 0):.3f} bvi={hdata.get('bvi', 0):.3f})")
    print()

    print(f"{'═' * 60}")
    return 0


# ─── iid ──────────────────────────────────────────────────────
def cmd_iid(args):
    """IID dimension scaling profile: per-ray scaling, quadrants, flow ratios."""
    ray_or_level = args.ray_or_level

    try:
        profile = dscaling.get_full_profile(ray_or_level)
    except (ValueError, KeyError) as e:
        print(red(f"❌ {e}"))
        return 1

    flow = dscaling.get_flow_ratio(ray_or_level)
    dominant = dscaling.get_dominant_dimension(ray_or_level)
    ray_name = dscaling._resolve_input(ray_or_level)
    levels = dscaling.get_levels_for_ray(ray_name)

    # Compute all quadrant scaling values
    all_quads = {}
    for q in dscaling.VALID_QUADRANTS:
        all_quads[q] = dscaling.get_quadrant_scaling(ray_name, q)

    # Balance validation
    dims = profile["dimensions"]
    balance = dscaling.validate_dimension_balance(
        interior=dims.get("interior"),
        exterior=dims.get("exterior"),
        individual=dims.get("individual"),
        collective=dims.get("collective"),
    )

    result = {
        "ray": ray_name,
        "levels": levels,
        "dimensions": profile["dimensions"],
        "quadrants": all_quads,
        "dominant_dimension": {"name": dominant[0], "value": dominant[1]},
        "flow_ratio": flow,
        "balance": balance,
    }

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\n{'═' * 60}"))
    print(bold(f"  IID SCALING PROFILE — {ray_name.upper()} RAY"))
    print(bold(f"{'═' * 60}\n"))

    print(bold("  Per-Dimension Scaling"))
    print(f"  {'─' * 56}")
    for dim_name in ("interior", "exterior", "individual", "collective"):
        val = dims.get(dim_name, 0)
        bar_len = int(val / 100 * 30)
        bar = "█" * bar_len + "░" * (30 - bar_len)
        print(f"    {dim_name:12s}: {bar} {val:.1f}%")
    print()

    print(bold("  Quadrant Scaling"))
    print(f"  {'─' * 56}")
    for q in ("UL", "UR", "LL", "LR"):
        val = all_quads[q]
        bar_len = int(val / 100 * 30)
        bar = "█" * bar_len + "░" * (30 - bar_len)
        print(f"    {q:4s}: {bar} {val:.1f}%")
    print()

    print(bold("  Flow Ratio"))
    print(f"  {'─' * 56}")
    print(f"    Autonomous: {flow['autonomous_pct']:.1f}%")
    print(f"    Channeled:  {flow['channeled_pct']:.1f}%")
    print(f"    {dim(flow['description'])}")
    print()

    print(bold(f"  Dominant Dimension: {dominant[0]} ({dominant[1]:.1f}%)"))
    print(f"{'═' * 60}")
    return 0


# ─── spectrum ──────────────────────────────────────────────────
def cmd_spectrum(args):
    """Spectral analysis: Laplacian eigenvalues, Fiedler vector, connectivity."""
    import numpy as np

    holon_id = args.holon_id
    nodes, edges, holon = _build_holon_graph_for_holon(holon_id)
    if nodes is None:
        print(red(f"❌ Cannot build graph for: {holon_id}"))
        return 1

    G = trisk.build_holon_graph(nodes, edges)
    n = G.number_of_nodes()
    m = G.number_of_edges()

    if n < 2:
        print(yellow(f"⚠️  Graph too small for spectral analysis ({n} nodes, {m} edges)"))
        return 0

    eigenvalues, eigenvectors = trisk._spectral_decomposition(G)
    fiedler_vec = trisk.compute_fiedler_vector(G)
    fiedler_val = trisk.compute_fiedler_value(G)
    oci = trisk.compute_oci(G)
    kirchhoff = trisk.compute_kirchhoff_index(G)

    # Connectivity assessment
    import networkx as nx
    is_connected = nx.is_connected(G)
    num_components = nx.number_connected_components(G)
    diameter = nx.diameter(G) if is_connected else float("inf")
    avg_path = nx.average_shortest_path_length(G) if is_connected else float("inf")

    # Fiedler bisection
    node_list = list(G.nodes())
    cluster_A = [node_list[i] for i in range(n) if fiedler_vec[i] >= 0]
    cluster_B = [node_list[i] for i in range(n) if fiedler_vec[i] < 0]

    # Cut value (number of edges between clusters)
    cut_edges = sum(1 for u, v in G.edges() if (u in cluster_A and v in cluster_B) or (u in cluster_B and v in cluster_A))

    result = {
        "holon_id": holon_id,
        "graph": {"nodes": n, "edges": m},
        "eigenvalues": [float(e) for e in eigenvalues],
        "fiedler_value": fiedler_val,
        "fiedler_vector": {node_list[i]: float(fiedler_vec[i]) for i in range(n)},
        "oci": oci,
        "kirchhoff_index": kirchhoff,
        "connectivity": {
            "is_connected": is_connected,
            "num_components": num_components,
            "diameter": diameter if diameter != float("inf") else None,
            "avg_path_length": avg_path if avg_path != float("inf") else None,
        },
        "fiedler_bisection": {
            "cluster_A": cluster_A,
            "cluster_B": cluster_B,
            "cut_edges": cut_edges,
        },
    }

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\n{'═' * 60}"))
    print(bold(f"  SPECTRAL ANALYSIS — {holon_id}"))
    print(bold(f"{'═' * 60}\n"))

    print(bold("  Graph Structure"))
    print(f"  {'─' * 56}")
    print(f"    Nodes: {n}    Edges: {m}")
    conn_str = green("CONNECTED") if is_connected else red("DISCONNECTED")
    print(f"    Status: {conn_str}  ({num_components} component{'s' if num_components != 1 else ''})")
    if is_connected:
        print(f"    Diameter: {diameter}    Avg Path: {avg_path:.2f}")
    print()

    print(bold("  Laplacian Eigenvalue Spectrum"))
    print(f"  {'─' * 56}")
    for i, ev in enumerate(eigenvalues):
        label = f"λ{i+1}"
        bar_len = min(int(ev / max(eigenvalues[-1], 1) * 40), 40)
        bar = "█" * bar_len + "░" * (40 - bar_len)
        print(f"    {label:5s}: {bar} {ev:.4f}")
    print()

    print(bold("  Fiedler Vector Analysis"))
    print(f"  {'─' * 56}")
    print(f"    Fiedler Value (λ₂): {fiedler_val:.4f}")
    print(f"    OCI (Cohesion):      {oci:.4f}")
    print()

    print(bold("  Spectral Bisection"))
    print(f"  {'─' * 56}")
    print(f"    Cluster A ({len(cluster_A)} nodes): {', '.join(cluster_A[:8])}{'...' if len(cluster_A) > 8 else ''}")
    print(f"    Cluster B ({len(cluster_B)} nodes): {', '.join(cluster_B[:8])}{'...' if len(cluster_B) > 8 else ''}")
    print(f"    Cut Edges: {cut_edges}")
    print()

    # Per-node Fiedler values
    print(bold("  Node Fiedler Contributions"))
    print(f"  {'─' * 56}")
    fv_sorted = sorted(result["fiedler_vector"].items(), key=lambda x: abs(x[1]), reverse=True)
    for node, val in fv_sorted[:10]:
        cluster = "A" if val >= 0 else "B"
        print(f"    {node:30s}  u₂={val:+.4f}  [cluster {cluster}]")
    print()

    print(bold(f"  Kirchhoff Index: {kirchhoff:.2f}"))
    print(f"{'═' * 60}")
    return 0


# ─── simulate ──────────────────────────────────────────────────
def cmd_simulate(args):
    """Forward simulation: replicator dynamics over N steps."""
    import numpy as np

    holon_id = args.holon_id
    steps = args.steps or 20

    holon = find_holon_by_id(holon_id)
    if not holon:
        print(red(f"❌ Not found: {holon_id}"))
        return 1

    # Load archetype states for this holon to build fitness/population vectors
    from lib.holon import discover_archetype_states, load_archetype_state
    import networkx as nx

    roles = discover_archetype_states(holon.path)
    if not roles:
        print(yellow(f"⚠️  No archetype states for {holon_id}. Creating synthetic population."))
        # Fallback: build a synthetic 4-strategy system
        strategies = ["eros", "agape", "agency", "communion"]
        np.random.seed(42)
        x0 = np.random.dirichlet(np.ones(4))
    else:
        # Build population from drives
        strategies = []
        x0_vals = []
        for r in roles:
            s = load_archetype_state(holon.path, r)
            if s and s.drives:
                # Use the average of the 4 drives as this strategy's weight
                avg_drive = np.mean([s.drives.get(k, 0.5) for k in ("eros", "agape", "agency", "communion")])
                strategies.append(r)
                x0_vals.append(avg_drive)

        if not strategies:
            print(yellow(f"⚠️  Could not load drives from archetype states. Using synthetic."))
            strategies = ["eros", "agape", "agency", "communion"]
            np.random.seed(42)
            x0_vals = list(np.random.dirichlet(np.ones(4)))

    x0 = np.array(x0_vals, dtype=float)
    total = x0.sum()
    if total > 0:
        x0 = x0 / total
    else:
        x0 = np.ones_like(x0) / len(x0)

    # Build a simple fitness matrix (identity + small cross-terms)
    m = len(strategies)
    np.random.seed(42)
    P = np.eye(m) * 0.5 + np.random.uniform(0, 0.1, (m, m))
    P = (P + P.T) / 2  # symmetric

    # Simulate
    trajectory = [x0.copy()]
    for _ in range(steps):
        x_new = trisk.replicator_dynamics(P, trajectory[-1], dt=0.1)
        trajectory.append(x_new)

    # Build result
    traj_dict = {}
    for t, x in enumerate(trajectory):
        traj_dict[t] = {strategies[i]: float(x[i]) for i in range(m)}

    # Equilibrium analysis
    x_final = trajectory[-1]
    x_initial = trajectory[0]
    shifts = {strategies[i]: float(x_final[i] - x_initial[i]) for i in range(m)}
    winners = [strategies[i] for i in range(m) if shifts[strategies[i]] > 0.01]
    losers = [strategies[i] for i in range(m) if shifts[strategies[i]] < -0.01]

    result = {
        "holon_id": holon_id,
        "steps": steps,
        "strategies": strategies,
        "payoff_matrix": P.tolist(),
        "initial_state": traj_dict[0],
        "final_state": traj_dict[steps],
        "trajectory": traj_dict,
        "shifts": shifts,
        "growing": winners,
        "declining": losers,
    }

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\n{'═' * 60}"))
    print(bold(f"  REPLICATOR DYNAMICS — {holon_id}"))
    print(bold(f"  ({steps} steps, dt=0.1)\n"))
    print(bold(f"{'═' * 60}\n"))

    print(bold("  Strategy Evolution"))
    print(f"  {'─' * 56}")
    for i, s in enumerate(strategies):
        init_val = x_initial[i]
        final_val = x_final[i]
        shift = shifts[s]
        arrow = "↗" if shift > 0.01 else ("↘" if shift < -0.01 else "→")
        color_fn = green if shift > 0.01 else (red if shift < -0.01 else dim)
        bar_len = int(final_val / max(x_final.max(), 0.01) * 30)
        bar = "█" * bar_len + "░" * (30 - bar_len)
        print(f"    {s:16s}: {bar} {init_val:.3f} → {final_val:.3f}  {color_fn(arrow + f' {shift:+.3f}')}")
    print()

    print(bold("  Trajectory (key frames)"))
    print(f"  {'─' * 56}")
    key_frames = [0, steps // 4, steps // 2, 3 * steps // 4, steps]
    header = f"    {'Step':>4s}"
    for s in strategies:
        header += f"  {s[:8]:>8s}"
    print(header)
    for t in key_frames:
        row = f"    {t:4d}"
        x = trajectory[t]
        for i in range(m):
            row += f"  {x[i]:8.3f}"
        print(row)
    print()

    if winners:
        print(bold(f"  Growing:  {', '.join(winners)}"))
    if losers:
        print(bold(f"  Declining: {', '.join(losers)}"))
    if not winners and not losers:
        print(dim("  System at equilibrium — no significant shifts."))
    print(f"{'═' * 60}")
    return 0


# ─── batch-lens ────────────────────────────────────────────────
def cmd_batch_lens(args):
    """Apply archetype lens across multiple holons matching a query."""
    from lib.holon import discover_holons

    query_str = args.query

    # Discover holons
    all_holons = list(discover_holons())
    if not all_holons:
        print(yellow("⚠️  No holons found in the knowledge base."))
        return 0

    # Filter holons by query string (match against holon_id, name, slug)
    matched = []
    for h in all_holons:
        hid = h.holon_id or ""
        name = (h.name or "").lower()
        slug = (h.path.name or "").lower()
        q = query_str.lower()
        if q in hid.lower() or q in name or q in slug:
            matched.append(h)

    if not matched:
        # Try as a directory path
        from pathlib import Path
        root = find_repo_root()
        qpath = root / query_str
        if qpath.is_dir():
            matched = [h for h in all_holons if str(h.path).startswith(str(qpath))]

    if not matched:
        print(yellow(f"⚠️  No holons matched query '{query_str}'"))
        print(dim(f"   Total holons in KB: {len(all_holons)}"))
        return 0

    print(dim(f"  Matching holons: {len(matched)}/{len(all_holons)}"))

    # Apply lens to each matched holon
    results = []
    errors = []
    for h in matched[:50]:  # cap at 50 to avoid timeout
        result = lens.apply_lens(h.holon_id)
        if "error" in result:
            errors.append(result["error"])
        else:
            results.append(result)

    if not results:
        print(red(f"❌ No successful lens analyses. Errors: {len(errors)}"))
        for e in errors[:5]:
            print(dim(f"  • {e}"))
        return 1

    # Aggregate metrics
    avg_gz = _np.mean([r.get("metrics", {}).get("G_z", 0) or 0 for r in results])
    avg_pz = _np.mean([r.get("metrics", {}).get("P_z", 0) or 0 for r in results])
    avg_total = _np.mean([r.get("metrics", {}).get("total_health", 0) or 0 for r in results])

    # Health distribution
    health_counts = {}
    for r in results:
        h = r.get("health_rating", "unknown")
        health_counts[h] = health_counts.get(h, 0) + 1

    # Shadow aggregation
    all_shadows = []
    for r in results:
        shadows = r.get("shadows", {}).get("archetypes", {})
        for arch_name, sdata in shadows.items():
            for shadow in sdata.get("active_shadows", []):
                all_shadows.append({
                    "holon": r.get("holon_id"),
                    "archetype": arch_name,
                    "shadow": shadow,
                })

    # Pattern detection
    patterns = []
    if len(results) > 2:
        gz_vals = [r.get("metrics", {}).get("G_z", 0) or 0 for r in results]
        if max(gz_vals) - min(gz_vals) > 0.5:
            patterns.append({"type": "wide_Gz_spread", "description": f"G_z range: {min(gz_vals):.2f}–{max(gz_vals):.2f}"})

        health_set = set(health_counts.keys())
        if len(health_set) > 2:
            patterns.append({"type": "mixed_health", "description": f"Health ratings: {health_counts}"})

    result = {
        "query": query_str,
        "holon_count": len(results),
        "error_count": len(errors),
        "holon_ids": [r.get("holon_id") for r in results],
        "avg_metrics": {
            "G_z": avg_gz,
            "P_z": avg_pz,
            "total_health": avg_total,
        },
        "health_distribution": health_counts,
        "shadow_count": len(all_shadows),
        "top_shadows": all_shadows[:20],
        "patterns": patterns,
    }

    if args.json:
        out(result, as_json=True)
        return 0

    print(bold(f"\n{'═' * 60}"))
    print(bold(f"  BATCH LENS — '{query_str}'"))
    print(bold(f"{'═' * 60}\n"))

    print(bold("  Aggregate Metrics"))
    print(f"  {'─' * 56}")
    print(f"    Holons Analyzed: {len(results)}")
    print(f"    Avg G_z:         {avg_gz:.3f}")
    print(f"    Avg P_z:         {avg_pz:.3f}")
    print(f"    Avg Total:       {avg_total:.3f}")
    print()

    print(bold("  Health Distribution"))
    print(f"  {'─' * 56}")
    for h, cnt in sorted(health_counts.items(), key=lambda x: -x[1]):
        color_fn = {"thriving": green, "healthy": green, "developing": yellow, "shadow_heavy": red, "depleted": red}.get(h, dim)
        bar = "█" * cnt
        print(f"    {h:16s}: {bar} {cnt}")
    print()

    print(bold(f"  Active Shadows: {len(all_shadows)}"))
    if all_shadows:
        # Count by archetype
        arch_counts = {}
        for s in all_shadows:
            a = s["archetype"]
            arch_counts[a] = arch_counts.get(a, 0) + 1
        for a, c in sorted(arch_counts.items(), key=lambda x: -x[1])[:8]:
            label = arch.ARCHETYPE_LABELS.get(a, a)
            print(f"    {label:20s}: {c}")
    print()

    if patterns:
        print(bold("  Patterns Detected"))
        print(f"  {'─' * 56}")
        for p in patterns:
            print(f"    • {p['type']}: {p['description']}")
        print()

    print(f"{'═' * 60}")

# ─── attractor: unified attractor-field A(H) operations ───────────────────

def cmd_attractor(args):
    """Attractor-field operations (Doc 20). Subcommand dispatched via args.subcmd."""
    from lib import attractor as af

    if args.subcmd == "show":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        field = af.AttractorField.read_from_meta(h)
        if not field or args.recompute:
            field = af.AttractorField.compute(h)
        if args.json:
            out(field.to_dict(), as_json=True)
        else:
            print(bold(f"Attractor-Field A(H) for {h.holon_id}"))
            print(f"  computed_at: {field.computed_at}")
            print(f"  A_M (Matrix):       mag={field.A_M.magnitude:.3f}  sign={field.A_M.sign:+d}")
            print(f"  A_P (Potentiator):  mag={field.A_P.magnitude:.3f}  sign={field.A_P.sign:+d}")
            print(f"  A_G (Great-Way):    mag={field.A_G.magnitude:.3f}  polarity={field.A_G.polarity}")
            print(f"  Γ (Coupling):       Ag={field.Gamma.Ag:.2f} Cm={field.Gamma.Cm:.2f} "
                  f"Er={field.Gamma.Er:.2f} Agp={field.Gamma.Agp:.2f}")
            print(f"                     balance={field.Gamma.balance_multiplier:.3f}  "
                  f"ray_center={field.Gamma.ray_center}")
            pi_str = f"{field.pi:+.3f}" if field.pi is not None else "noble (closed)"
            print(f"  π (polarity):       {pi_str}")
            print(f"  type_class:         {field.type_class}")
            print(f"  choice_flag:        {field.choice_flag or '—'}")
            print(f"  stability:          {green('STABLE') if field.stability.is_stable_type else red('transient')}"
                  f"  (self_consistent={field.stability.self_consistent}, "
                  f"bondable={field.stability.bondable}, persistent={field.stability.persistent})")
            print(f"  basin_topology:     {af.basin_topology(field)}")
        return 0

    if args.subcmd == "compute":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        field = af.AttractorField.compute(h)
        if not args.dry_run:
            field.write_to_meta(h)
            print(green(f"✓ Computed and wrote attractor_field to {h.holon_id}/_meta.yaml"))
        else:
            print(yellow(f"(dry-run) would write attractor_field to {h.holon_id}/_meta.yaml"))
        if args.json:
            out(field.to_dict(), as_json=True)
        return 0

    if args.subcmd == "compare":
        h1 = find_holon_by_id(args.holon_id_1)
        h2 = find_holon_by_id(args.holon_id_2)
        if not h1:
            print(red(f"Holon not found: {args.holon_id_1}")); return 1
        if not h2:
            print(red(f"Holon not found: {args.holon_id_2}")); return 1
        f1 = af.AttractorField.read_from_meta(h1) or af.AttractorField.compute(h1)
        f2 = af.AttractorField.read_from_meta(h2) or af.AttractorField.compute(h2)
        r = af.resonance(f1, f2)
        if args.json:
            out({"resonance": r, "h1": f1.to_dict(), "h2": f2.to_dict()}, as_json=True)
        else:
            print(bold(f"Resonance R({args.holon_id_1}, {args.holon_id_2}) = {r:.4f}"))
            if r > 0.7:
                print(green("  → strong bonding predicted"))
            elif r > 0.3:
                print(yellow("  → moderate bonding possible"))
            else:
                print(red("  → weak or no bonding"))
            print(f"  h1 type: {f1.type_class}  basin: {af.basin_topology(f1)}")
            print(f"  h2 type: {f2.type_class}  basin: {af.basin_topology(f2)}")
        return 0

    if args.subcmd == "basin":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        field = af.AttractorField.read_from_meta(h) or af.AttractorField.compute(h)
        basin = af.basin_topology(field)
        if args.json:
            out({"holon_id": h.holon_id, "basin_topology": basin,
                 "type_class": field.type_class, "pi": field.pi,
                 "choice_flag": field.choice_flag}, as_json=True)
        else:
            print(bold(f"Basin topology for {h.holon_id}"))
            print(f"  topology:    {basin}")
            print(f"  type_class:  {field.type_class}")
            print(f"  π:           {field.pi:+.3f}" if field.pi is not None else "  π:           noble")
            print(f"  choice_flag: {field.choice_flag or '—'}")
            if basin == "sto-delocalized":
                print(cyan("  → STO basin: bonds into metallic/covalent collectives"))
            elif basin == "sts-localized":
                print(cyan("  → STS basin: bonds ionically, retains identity"))
            elif basin == "noble-collapsed":
                print(yellow("  → Noble: A_G collapsed, no coupling (Choice may reopen)"))
            else:
                print(red("  → Transient: not a stable type"))
        return 0

    if args.subcmd == "list":
        # List all holons in a given type-basin
        type_filter = args.type
        holons = list(discover_holons())
        if not holons:
            print(yellow("No holons discovered.")); return 0
        matches = af.find_by_type(holons, type_filter)
        if args.json:
            out({"type_class": type_filter, "holons": matches, "count": len(matches)}, as_json=True)
        else:
            print(bold(f"Holons with type_class='{type_filter}': {len(matches)}"))
            for hid in matches:
                print(f"  {hid}")
        return 0

    print(red(f"Unknown attractor subcommand: {args.subcmd}"))
    return 1


# ─── archetype: 8-role archetypal anatomy operations ──────────────────────

def cmd_archetype(args):
    """Archetypal anatomy operations (Doc 08, Doc 20 §5)."""
    from lib import archetype as ar
    from lib import attractor as af

    # Added support for local archetype creation/listing/reading
    if getattr(args, "subcmd", None) == "create":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}"))
            return 1
        count = ar.write_archetype_files(h.path)
        if args.json:
            out({"holon_id": args.holon_id, "count": count}, as_json=True); return 0
        print(green(f"✅ Wrote {count} archetype files for {args.holon_id}"))
        return 0

    if getattr(args, "subcmd", None) == "list":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}"))
            return 1
        roles = ar.list_archetypes(h.path)
        if args.json:
            out(roles, as_json=True); return 0
        if not roles:
            print(dim(f"No archetype files for {args.holon_id}"))
            return 0
        print(bold(f"Archetypes ({len(roles)}):"))
        for r in roles:
            label = ar.ARCHETYPE_LABELS.get(r, r)
            print(f"  ✓ {label}")
        return 0

    if getattr(args, "subcmd", None) == "read":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}"))
            return 1
        role = getattr(args, "role", None)
        if not role:
            print(red("❌ Provide a role (matrix, potentiator, catalyst, experience, significator, transformation, great_way, choice)"))
            return 1
        try:
            result = ar.read_archetype(h.path, role)
        except FileNotFoundError:
            print(red(f"❌ Archetype '{role}' not found for {args.holon_id}"))
            print(dim(f"Run: holos archetype create {args.holon_id}"))
            return 1
        if args.json:
            out(result, as_json=True); return 0
        path_str = str(h.path / "_Archetypes" / f"{role}.md")
        print(bold(f"\n{result['frontmatter'].get('label', role)}"))
        print(dim(f"  path: {path_str}"))
        print()
        print(result["body"])
        return 0

    if args.subcmd == "show":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        cfg = ar.generate_configuration(h)
        if args.json:
            out(cfg.to_dict(), as_json=True)
        else:
            print(bold(f"Archetypal Configuration for {h.holon_id}"))
            print(f"  {'Role':<5} {'Name':<15} {'Loop':<5} {'Kind':<10} {'Load':<6}")
            print(f"  {'─'*5} {'─'*15} {'─'*5} {'─'*10} {'─'*6}")
            for r in cfg.roles:
                print(f"  {r.code:<5} {r.name:<15} {r.loop:<5} {r.kind:<10} {r.load:.3f}")
            print()
            print(f"  Loop A throughput:     {cfg.loop_a_throughput:.3f}")
            print(f"  Loop B pressure:       {cfg.loop_b_pressure:.3f}")
            print(f"  Dominant role:         {cfg.dominant_role.code} ({cfg.dominant_role.name})")
            print(f"  Weakest role:          {cfg.weakest_role.code} ({cfg.weakest_role.name})")
        return 0

    if args.subcmd == "loop":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        cfg = ar.generate_configuration(h)
        loop = args.loop
        if loop == "A":
            status = ar.loop_a_status(cfg)
            label = "Loop A (Lesser Cycle — M·C·P·E)"
        elif loop == "B":
            status = ar.loop_b_status(cfg)
            label = "Loop B (Greater Cycle — S·T·G·Ch)"
        else:
            print(red(f"Invalid loop '{loop}'; use A or B")); return 1
        if args.json:
            out({"loop": loop, "status": status}, as_json=True)
        else:
            print(bold(label))
            for k, v in status.items():
                print(f"  {k}: {v}")
        return 0

    if args.subcmd == "balance":
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        cfg = ar.generate_configuration(h)
        field = af.AttractorField.read_from_meta(h) or af.AttractorField.compute(h)
        bal = ar.drive_balance(cfg, field.Gamma)
        if args.json:
            out(bal, as_json=True)
        else:
            print(bold(f"Drive Balance for {h.holon_id}"))
            print(f"  Γ (Coupling Tensor):")
            for drive, val in bal["Gamma"].items():
                print(f"    {drive}: {val:.3f}")
            print(f"  horizontal_balance: {bal['horizontal_balance']}")
            print(f"  vertical_balance:   {bal['vertical_balance']}")
            print(f"  balance_multiplier: {bal['balance_multiplier']}")
            print(f"  ray_center:         {bal['ray_center']}")
            print(f"  diagnosis:          {bal['diagnosis']}")
        return 0

    if args.subcmd == "named":
        # Show named archetypes (22) filtered by role or complex
        if args.role:
            # Normalize role: uppercase single letters, title-case "Ch"
            role = args.role.strip()
            if role.lower() == "ch":
                role = "Ch"
            else:
                role = role.upper()
            archs = ar.named_archetypes_for_role(role)
            label = f"role {role}"
        elif args.complex:
            cx = args.complex.capitalize()
            archs = ar.named_archetypes_for_complex(cx)
            label = f"complex {cx}"
        else:
            archs = [{"number": n, **info} for n, info in ar.NAMED_ARCHETYPES.items()]
            label = "all 22"
        if args.json:
            out(archs, as_json=True)
        else:
            print(bold(f"Named Archetypes ({label})"))
            print(f"  {'#':<3} {'Name':<22} {'Complex':<8} {'Role':<4}")
            print(f"  {'─'*3} {'─'*22} {'─'*8} {'─'*4}")
            for a in archs:
                print(f"  {a['number']:<3} {a['name']:<22} {a['complex']:<8} {a['role']:<4}")
        return 0

    if args.subcmd == "coupling":
        # Show the Loop A → Loop B coupling state
        h = find_holon_by_id(args.holon_id)
        if not h:
            print(red(f"Holon not found: {args.holon_id}")); return 1
        cfg = ar.generate_configuration(h)
        summary = ar.cycle_coupling_summary(cfg)
        if args.json:
            out(summary, as_json=True)
        else:
            print(bold(f"Cycle Coupling for {h.holon_id}"))
            for k, v in summary.items():
                print(f"  {k}: {v}")
        return 0

    print(red(f"Unknown archetype subcommand: {args.subcmd}"))
    return 1


# ─── health: G_z/P_z trusted-anchor metrics (Phase 1) ─────────────────────

def cmd_health(args):
    """Compute and display the G_z/P_z health metrics for a holon (Doc 06/07 §6)."""
    from lib import health as health_mod
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    if args.compute and not args.dry_run:
        metrics = health_mod.write_health_to_meta(h, agent="holos-cli")
    else:
        metrics = health_mod.read_health_from_meta(h) or health_mod.compute_health(h)
    if args.json:
        out(metrics.to_dict(), as_json=True)
    else:
        print(bold(f"Health Metrics for {h.holon_id}  [status: {metrics.synthesis_status}]"))
        print(f"  G_z (Agape, integrative efficiency): {metrics.G_z:.2f}  [{metrics.gz_state}]")
        print(f"  P_z (Eros, transcendental tension):  {metrics.P_z:.2f}  [{metrics.pz_state}]")
        print(f"  Total Metabolic Health (G_z * P_z):   {metrics.total_health:.2f}")
        print()
        print(f"  Horizontal drives:")
        print(f"    A_z (Agency):    {metrics.A_z:.2f}   (Ω_A = {metrics.omega_A:.4f})")
        print(f"    C_z (Communion): {metrics.C_z:.2f}   (σ_C = {metrics.sigma_C:.4f})")
        print(f"    B_H (balance):   {metrics.B_H:.4f}")
        print(f"  Vertical drives:")
        print(f"    B_V (balance):   {metrics.B_V:.4f}")
        print(f"    ∇Ψ (gradient):   {metrics.grad_psi:.4f}")
        print(f"    θ_alignment:     {metrics.theta_alignment:.4f} rad")
        print()
        print(f"  computed_at: {metrics.computed_at}")
    return 0


# ─── context: single-call context aggregation (Phase 2) ───────────────────

def cmd_context(args):
    """[DEPRECATED] Use `holos holograph <id>` instead — it includes shadow, ray, substrate, involution that context lacks."""
    """Fetch a ContextPack — single-call intra/inter/extra context for AI agents."""
    from lib.agent_api import HoloOS
    holo = HoloOS()
    pack = holo.fetch_context(args.holon_id, scope=args.scope, depth=args.depth,
                               include_analogues=not args.no_analogues)
    if pack.synthesis_status == "not-found":
        print(red(f"Holon not found: {args.holon_id}")); return 1
    if args.json:
        out(pack.to_dict(), as_json=True)
    elif args.yaml:
        print(pack.to_yaml())
    else:
        print(pack.to_prompt_block(token_budget=args.token_budget or 4000))
    return 0


# ─── subgraph: typed hop-limited graph query (Phase 3) ────────────────────

def cmd_subgraph(args):
    """Extract a typed, hop-limited subgraph from the relationship graph."""
    from lib.query_graph import QueryBuilder
    qb = QueryBuilder().start_at(args.holon_id).hop(args.hops)
    if args.edge_type:
        qb = qb.edge_type(args.edge_type)
    if args.bridge_type:
        qb = qb.bridge_type(args.bridge_type)
    if args.scale:
        qb = qb.scale(args.scale)
    if args.type_class:
        qb = qb.type_class(args.type_class)
    if args.canonical_only:
        qb = qb.canonical_only()
    if args.resonance_above is not None:
        qb = qb.resonance_above(args.resonance_above)
    if args.same_basin:
        qb = qb.same_basin()
    sg = qb.execute()
    fmt = getattr(args, 'format', 'text')
    if args.json or fmt == 'json':
        out(sg.to_dict(), as_json=True)
    elif fmt == 'toon':
        lines = [f"╔══ SUBGRAPH ════════════════════════════════════════════════════════╗"]
        lines.append(f"║ From: {args.holon_id}  |  hops={args.hops}  |  nodes={len(sg.nodes)}  |  edges={len(sg.edges)}")
        lines.append(f"╚════════════════════════════════════════════════════════════════════╝")
        lines.append("")
        lines.append(f"┌─ NODES ────────────────────────────────────────────────────────────┐")
        for n in sg.nodes:
            dist = sg.hop_distances.get(n.holon_id, "?")
            lines.append(f"│  [{dist}] {n.holon_id} ({n.name}) [{n.synthesis_status}]")
            lines.append(f"│      type: {n.holon_type}  |  scale: {n.scale_code}  |  type_class: {n.type_class}")
        lines.append(f"└────────────────────────────────────────────────────────────────────┘")
        if sg.bond_breakdown:
            lines.append(f"  bond breakdown: {sg.bond_breakdown}")
        print("\n".join(lines))
    else:
        print(bold(f"Subgraph from {args.holon_id} (hops={args.hops})"))
        print(f"  nodes: {len(sg.nodes)}  edges: {len(sg.edges)}")
        if sg.bond_breakdown:
            print(f"  bond breakdown: {sg.bond_breakdown}")
        for n in sg.nodes:
            dist = sg.hop_distances.get(n.holon_id, "?")
            print(f"  [{dist}] {n.holon_id} ({n.name}) — {n.holon_type} / {n.type_class} [{n.synthesis_status}]")
    return 0


# ─── specialize: Doc 09e General Holonic Template (Phase 6) ──────────────

def cmd_specialize(args):
    """Compute the 5-step specialization cycle for a holon (Doc 09e)."""
    from lib import specialization as spec
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    if args.compute and not args.dry_run:
        cycle = spec.write_specialization_to_meta(h, agent="holos-cli")
    else:
        cycle = spec.read_specialization_from_meta(h) or spec.compute_specialization(h)
    if args.json:
        out(cycle.to_dict(), as_json=True)
    else:
        print(bold(f"Specialization Cycle for {h.holon_id}  [status: {cycle.synthesis_status}]"))
        print(f"  Resolution R={cycle.resolution_R}, substrate={cycle.substrate_type}")
        print()
        print(f"  Step 1 — Catalytic Interference:")
        print(f"    detected: {cycle.step1_interference.detected}")
        print(f"    G_z deficit: {cycle.step1_interference.gz_deficit:.2f}")
        print(f"    catalyst_classes: {cycle.step1_interference.catalyst_classes}")
        print(f"    interference_pairs: {cycle.step1_interference.interference_pairs}")
        print(f"    substrate_contamination: {cycle.step1_interference.substrate_contamination:.3f}")
        print()
        print(f"  Step 2 — Membrane Formation: {len(cycle.step2_membranes)} membrane(s)")
        for m in cycle.step2_membranes:
            print(f"    [{m.membrane_type}] perm={m.selective_permeability:.3f} isolation={m.pathway_isolation:.3f} pathways={m.compartmentalized_pathways}")
        print()
        print(f"  Step 3 — Sub-Holonic Lesser-Cycles: {len(cycle.step3_sub_holons)} sub-holon(s)")
        for s in cycle.step3_sub_holons[:5]:
            print(f"    {s.name}: M={s.matrix:.2f} P={s.potentiator:.2f} C={s.catalyst:.2f} E={s.experience:.2f}")
        print()
        print(f"  Step 4 — Parent Greater-Cycle Integration:")
        print(f"    significator_mass: {cycle.step4_parent_integration.significator_mass:.3f}")
        print(f"    transformation_threshold: {cycle.step4_parent_integration.transformation_threshold}")
        print(f"    transformation_fired: {cycle.step4_parent_integration.transformation_fired}")
        print()
        print(f"  Step 5 — Spirit Coherence:")
        print(f"    coherence_level: {cycle.step5_spirit_coherence.coherence_level:.3f}")
        print(f"    fragmentation_risk: {cycle.step5_spirit_coherence.fragmentation_risk:.3f}")
        print(f"    coordination_signal: {cycle.step5_spirit_coherence.coordination_signal}")
    return 0


# ─── shadow: standalone shadow config command ────────────────────────────

def cmd_shadow(args):
    """Show the dark/golden shadow configuration and A_M/A_P sign mapping (Doc 08.5 §2)."""
    from lib.shadow import compute_shadow, read_shadow_from_meta
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    sc = read_shadow_from_meta(h) or compute_shadow(h)
    if args.json:
        out(sc.to_dict(), as_json=True)
    else:
        print(bold(f"Shadow Config for {h.holon_id}  [status: {sc.synthesis_status}]"))
        print(f"  Dark shadow (Matrix-side):")
        print(f"    addiction: {sc.dark_addiction:.3f}  |  allergy: {sc.dark_allergy:.3f}  → A_M sign: {sc.a_m_sign:+d}")
        print(f"  Golden shadow (Potentiator-side):")
        print(f"    addiction: {sc.golden_addiction:.3f}  |  allergy: {sc.golden_allergy:.3f}  → A_P sign: {sc.a_p_sign:+d}")
        print(f"  Valence type: {sc.valence_type}")
        print(f"  Specialization trigger: {sc.specialization_trigger}")
    return 0


# ─── ray: standalone ray-center command ──────────────────────────────────

def cmd_ray(args):
    """Show the ray-center (vibrational frequency), crystallization, and transmutation phase (Doc 08.2)."""
    from lib.ray_center import compute_ray_center, read_ray_center_from_meta
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    rc = read_ray_center_from_meta(h) or compute_ray_center(h)
    if args.json:
        out(rc.to_dict(), as_json=True)
    else:
        print(bold(f"Ray Center for {h.holon_id}  [status: {rc.synthesis_status}]"))
        print(f"  Current ray: {rc.ray} (D{rc.density})  |  crystallization: {rc.crystallization:.1%}")
        print(f"  Transmutation phase: {rc.transmutation_phase}")
        print(f"  Sub-density: {rc.sub_density}")
        print(f"  Veil status: {rc.veil_status}")
    return 0


# ─── project: cross-axis predictive projection (discovery) ────────────────

def cmd_project(args):
    """Project a holon's coordinate to a different octave/density/composition (predictive discovery)."""
    from lib.frequency import (FrequencyCoordinate, project_to_octave,
                                project_to_density, project_to_sub_density,
                                project_to_composition, composition_to_count)
    h = find_holon_by_id(args.holon_id)
    if not h:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    coord = FrequencyCoordinate.from_meta(h.meta)
    coord.slug = h.holon_id or h.path.name

    if args.to_octave:
        projected = project_to_octave(coord, args.to_octave)
    elif args.to_density:
        projected = project_to_density(coord, int(args.to_density))
    elif args.to_sub_density:
        projected = project_to_sub_density(coord, int(args.to_sub_density))
    elif args.to_composition:
        projected = project_to_composition(coord, int(args.to_composition))
    elif args.to_collectivity:
        projected = project_to_collectivity(coord, float(args.to_collectivity))
    elif args.to_realm:
        from lib.frequency import project_to_realm
        projected = project_to_realm(coord, args.to_realm)
    else:
        print(red("Must specify --to-octave, --to-density, --to-sub-density, --to-composition, --to-collectivity, or --to-realm")); return 1

    if args.json:
        out(projected.to_dict(), as_json=True)
    else:
        from lib.frequency import collectivity_to_count
        print(bold(f"Projection: {coord.holon_id} → {projected.holon_id}"))
        print(f"  Verticality: {projected.verticality}  |  Ray: {projected.ray} (D{projected.density})")
        print(f"  Substrate: {projected.substrate}  |  Veil: {projected.veil_status}")
        print(f"  Collectivity: C{projected.collectivity:.1f} (~{collectivity_to_count(projected.collectivity):,} constituents)")
        print(f"  Realm: {projected.realm}  |  Accessible: {', '.join(projected.accessible_realms)}")
        print(f"  Metabolic defaults: eta_M={projected.defaults['eta_M']}, eta_P={projected.defaults['eta_P']}, "
              f"eros={projected.defaults['eros']}, agape={projected.defaults['agape']}")
        if projected.slug == "<undiscovered>":
            print(yellow(f"  ⚠ Undiscovered entity — substrate unknown, metabolic state predictable from coordinate"))
    return 0


# ─── explore: holographic neighborhood exploration (PRIMARY RESEARCH TOOL) ──

def cmd_explore(args):
    """Explore the holographic neighborhood of a focal holon — the primary research interface."""
    from lib.exploration import HolographicExplorer, render_toon
    explorer = HolographicExplorer()

    include = args.include.split(",") if args.include else None
    exclude = args.exclude.split(",") if args.exclude else None

    # ── Universal-navigation output-modes (per 08.8.13) ──
    # If --law, --quantum, or --veil is specified, show that output-mode INSTEAD of
    # the default TOON exploration (these are alternative views of the same holon).
    if getattr(args, 'law', False):
        return _output_mode_law(args)
    if getattr(args, 'quantum', False):
        return _output_mode_quantum(args)
    if getattr(args, 'veil', False):
        return _output_mode_veil(args)

    result = explorer.explore(
        holon_id=args.holon_id,
        intra_depth=args.intra,
        extra_depth=args.extra,
        density=args.density,
        include=include,
        exclude=exclude,
        token_budget=args.token_budget,
    )

    if "error" in result.metadata:
        print(red(result.metadata["error"])); return 1

    if args.json:
        import json
        out({
            "focal": result.focal,
            "extra": result.extra,
            "intra": result.intra,
            "metadata": result.metadata,
        }, as_json=True)
    else:
        print(render_toon(result))
    return 0


def _output_mode_law(args):
    """OUTPUT MODE: Show which Primal Distortion each substrate-layer carries (per 08.8.7).
    
    Universal-navigation output-mode for `holos holograph <id> --law`.
    Works for any holon at any octave (N-infinity to N+infinity) by reading the
    holon's density from its frequency coordinate and querying the substrate-layer
    ↔ Law correspondence.
    """
    from lib.primal_distortion import query_law_for_density, format_law_query_result, get_three_distortions_framework
    from lib.holon import Holon
    from lib.frequency import FrequencyCoordinate
    
    h = Holon(args.holon_id)
    if not h.path:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    
    coord = FrequencyCoordinate.from_meta(h.meta)
    
    print(bold(f"PRIMAL DISTORTION QUERY (Law output-mode)"))
    print(f"Holon: {args.holon_id}")
    print(f"Coordinate: {coord.coordinate_label} (Octave {coord.octave}, D{coord.density} {coord.ray}, S{coord.sub_density})")
    print(f"Realm: {coord.realm}")
    print()
    
    # Show the Law for the holon's current density
    result = query_law_for_density(coord.density)
    print(format_law_query_result(result))
    print()
    
    # Show the Laws for ALL substrate-layers (if the holon has multiple)
    if coord.density > 1:
        print(bold("SUBSTRATE-LAYER LAW CORRESPONDENCE (all layers):"))
        print(f"Per 08.8.7 §6.2 (J-INV-7 resolved — strict 1:1 mapping):")
        print()
        for d in range(1, coord.density + 1):
            r = query_law_for_density(d)
            law_name = r.law_carried if r.law_carried else "(our octave's contribution)"
            print(f"  D{d} ({r.ray}-ray): {law_name} — {r.establishing_octave}")
            print(f"    {r.what_it_carries}")
        print()
    
    # Show the three-distortions framework summary
    print(bold("THREE DISTORTIONS FRAMEWORK (two modes):"))
    print(f"  Developmental mode (cross-octave): each Law established by a prior octave")
    print(f"    N-3 → Free Will | N-2 → Love | N-1 → Light | N → Gross (ours)")
    print(f"  Structural mode (within-octave): each Law is a dimensional layer (realm)")
    print(f"    Causal = Free Will | Subtle = Light | Gross = downstream | Logos = Love-pivot")
    
    if args.json:
        framework = get_three_distortions_framework()
        out({"holon_id": args.holon_id, "coordinate": coord.coordinate_label,
             "current_density_law": result.to_dict(),
             "framework": framework}, as_json=True)
    return 0


def _output_mode_quantum(args):
    """OUTPUT MODE: Show quantum-phenomenon-to-Law mappings at D1 (per 08.8.8).
    
    Universal-navigation output-mode for `holos holograph <id> --quantum`.
    Shows how the three Laws manifest at the Quantum-Realm (Gross.D1) for this holon.
    """
    from lib.primal_distortion import QUANTUM_LAW_MAP, ESTABLISHING_OCTAVES, query_law_for_density
    from lib.holon import Holon
    from lib.frequency import FrequencyCoordinate
    
    h = Holon(args.holon_id)
    if not h.path:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    
    coord = FrequencyCoordinate.from_meta(h.meta)
    
    print(bold(f"QUANTUM-REALM SIGNATURE (Quantum output-mode)"))
    print(f"Holon: {args.holon_id}")
    print(f"Coordinate: {coord.coordinate_label}")
    print(f"Navigating to: D1 substrate-layer (Quantum-Realm)")
    print()
    print(f"The holon's D1 substrate-layer (Quantum-Realm) expresses all three Laws:")
    print()
    
    for phenomenon, info in QUANTUM_LAW_MAP.items():
        law = info["law"]
        if law == "choice":
            law_display = "Choice (Ch) at Gross depth"
        else:
            law_display = ESTABLISHING_OCTAVES.get(law, {}).get("distortion_name", law)
        print(f"  {law_display} ({info['establishing_octave']}'s harvest) at D1:")
        # Human-readable phenomenon name
        phenom_display = {
            "superposition": "Superposition",
            "entanglement": "Entanglement",
            "wave_particle_duality": "Wave-particle duality",
            "wave_function_collapse": "Wave-function collapse",
        }.get(phenomenon, phenomenon)
        print(f"    Phenomenon: {phenom_display}")
        print(f"    Meaning: {info['meaning']}")
        print()
    
    print(f"Veil status at D{coord.density}: {coord.veil_status.upper()}")
    if coord.density == 3:
        # Universal terminology as primary (per 08.8.18 J-HUS-2)
        print(f"  The Veil is ACTIVE — the holon cannot directly perceive the Law-structure at D1.")
        print(f"  This Veil-Gated Perceptual Asymmetry is the structural signature at D3.")
        # D3-experiential annotation (only when --d3-annotations is set, per J-HUS-2)
        if getattr(args, 'd3_annotations', False):
            print(f"  (D3-experiential: this is why quantum mechanics appears 'weird' or 'counter-intuitive'")
            print(f"   to D3 consciousness — the Veil prevents direct perception of the Law-structure.)")
    
    if args.json:
        out({"holon_id": args.holon_id, "coordinate": coord.coordinate_label,
             "quantum_law_map": QUANTUM_LAW_MAP,
             "veil_status": coord.veil_status}, as_json=True)
    return 0


def _output_mode_veil(args):
    """OUTPUT MODE: Show Veil status and what it gates (per 08.8.3 §3.3).
    
    Universal-navigation output-mode for `holos holograph <id> --veil`.
    Shows the Veil's status at the holon's current density and what it gates
    (cross-octave involutionary access vs within-octave realm-access).
    """
    from lib.holon import Holon
    from lib.frequency import FrequencyCoordinate
    
    h = Holon(args.holon_id)
    if not h.path:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    
    coord = FrequencyCoordinate.from_meta(h.meta)
    
    print(bold(f"VEIL STATUS (Veil output-mode)"))
    print(f"Holon: {args.holon_id}")
    print(f"Coordinate: {coord.coordinate_label}")
    print()
    print(f"  Veil status at D{coord.density} ({coord.ray}-ray): {coord.veil_status.upper()}")
    print()
    
    # Veil status meanings
    veil_meanings = {
        "absent": "No consciousness to veil — the holon has no self-consciousness to gate.",
        "active": "The Veil gates conscious access to the cross-octave established Laws. Self-conscious sub-Logoi need the Veil for authentic choice.",
        "thinning": "Higher-density entities begin to perceive the Laws consciously. The Veil is thinning as the holon approaches D5.",
        "dissolved": "The Veil has dissolved. The holon directly perceives the established Laws. Co-Creator consciousness.",
    }
    meaning = veil_meanings.get(coord.veil_status, "Unknown Veil status.")
    print(f"  Meaning: {meaning}")
    print()
    
    # Realm access (the Realm-Gate, distinct from the Veil per 08.8.3 §3.3)
    print(bold("REALM ACCESS (the Realm-Gate, distinct from the Veil):"))
    print(f"  Default realm at D{coord.density}: {coord.default_realm}")
    print(f"  Accessible realms: {', '.join(coord.accessible_realms)}")
    print()
    print(f"  Per 08.8.3 §3.3: The Veil (cross-octave involution membrane) and the Realm-Gate")
    print(f"  (within-octave consciousness-state gate) are TWO DIFFERENT membranes. Both thin")
    print(f"  at D4+ and dissolve at D5+, but they are conceptually distinct.")
    
    # D3-experiential annotations (only when --d3-annotations is set, per 08.8.18 J-HUS-2)
    if getattr(args, 'd3_annotations', False):
        print()
        print(bold("D3-EXPERIENTIAL ANNOTATIONS (per --d3-annotations flag):"))
        realm_d3 = {"Gross": "waking consciousness", "Subtle": "dreaming",
                    "Causal": "deep dreamless sleep"}
        d3_default = realm_d3.get(coord.default_realm, "?")
        print(f"  Default realm ({coord.default_realm}) = D3-experiential: {d3_default}")
        d3_accessible = [f"{r} ({realm_d3.get(r, '?')})" for r in coord.accessible_realms]
        print(f"  Accessible realms: {', '.join(d3_accessible)}")
        if coord.veil_status == "active":
            print(f"  Veil ACTIVE = D3-experiential: the holon cannot directly perceive the")
            print(f"  Law-structure (this is the source of 'quantum weirdness' and 'mystery').")
    
    if args.json:
        out({"holon_id": args.holon_id, "coordinate": coord.coordinate_label,
             "veil_status": coord.veil_status, "veil_meaning": meaning,
             "default_realm": coord.default_realm,
             "accessible_realms": coord.accessible_realms}, as_json=True)
    return 0


# ─── lineage: universal cross-octave ancestry/descent (NEW per 08.8.13) ────

def cmd_lineage(args):
    """Trace a holon's cross-octave ancestry (N-infinity to N) and descent (N to N+infinity).
    
    Per 08.8.13 §2.4, this is the ONE new universal command — it navigates the cross-octave
    axis, which the existing commands (holograph, project, context) don't cover.
    
    Usage:
        holos lineage <id>                    # default: 4 octaves of ancestry
        holos lineage <id> --ancestry 4       # trace 4 octaves back (N, N-1, N-2, N-3)
        holos lineage <id> --descent 2        # trace 2 octaves forward (N, N+1, N+2)
        holos lineage <id> --law              # show which Law each octave established
        holos lineage <id> --weight           # show the "weight" each prior octave contributes
        holos lineage <id> --big-bang         # show the Big Bang as the N-1→N transition
    """
    from lib.primal_distortion import get_cross_octave_lineage, ESTABLISHING_OCTAVES
    from lib.holon import Holon
    from lib.frequency import FrequencyCoordinate
    
    h = Holon(args.holon_id)
    if not h.path:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    
    coord = FrequencyCoordinate.from_meta(h.meta)
    
    ancestry_depth = args.ancestry or 4
    descent_depth = args.descent or 0
    
    print(bold(f"CROSS-OCTAVE LINEAGE"))
    print(f"Holon: {args.holon_id}")
    print(f"Current coordinate: {coord.coordinate_label} (Octave {coord.octave}, D{coord.density} {coord.ray})")
    print()
    
    # Ancestry (backward)
    if ancestry_depth > 0:
        print(bold(f"ANCESTRY ({ancestry_depth} octaves back, per 08.8.7):"))
        lineage = get_cross_octave_lineage(octave="N", depth=ancestry_depth)
        for entry in lineage:
            oct = entry["octave"]
            dist = entry["distortion"]
            name = entry["name"]
            behind_veil = entry["behind_veil"]
            veil_str = " (behind Veil)" if behind_veil else " (we are here)"
            
            if dist:
                law_name = ESTABLISHING_OCTAVES.get(dist, {}).get("distortion_name", dist)
                established = entry.get("what_it_established", "")
            else:
                law_name = "(pre-Law / indefinite)"
                established = entry.get("what_it_established", "")
            
            print(f"  {oct}: {name}{veil_str}")
            print(f"    Law/Distortion: {law_name}")
            if established:
                print(f"    Established: {established}")
            
            # --law flag: show the substrate-layer this octave corresponds to
            if args.law and dist:
                from lib.primal_distortion import SUBSTRATE_LAYER_LAW_MAP
                for d, layer in SUBSTRATE_LAYER_LAW_MAP.items():
                    if layer.get("establishing_octave") == oct:
                        print(f"    Substrate-layer: D{d} ({layer['ray']}-ray) — {layer['what_it_carries']}")
                        break
            
            # --weight flag: show the weight
            if args.weight and dist:
                weight_map = {
                    "N": "— (we are the current frontier)",
                    "N-1": "direct — our source-field's primary weight (D3 carries N-1's signature)",
                    "N-2": "third-deepest (D2 carries N-2's signature)",
                    "N-3": "deepest — the seed (D1 carries N-3's signature)",
                }
                weight = weight_map.get(oct, "unknown")
                print(f"    Weight: {weight}")
            
            print()
    
    # Descent (forward)
    if descent_depth > 0:
        print(bold(f"DESCENT ({descent_depth} octaves forward):"))
        print(f"  N+1: Pending our D7 harvest (TBD — our octave's contribution)")
        if descent_depth > 1:
            print(f"  N+2: TBD (depends on N+1's harvest)")
        if descent_depth > 2:
            print(f"  N+3: TBD")
        print(f"  (Future octaves are behind the Veil — undetermined until our D7 harvest completes)")
        print()
    
    # --big-bang flag: show the Big Bang as the N-1→N transition
    if args.big_bang:
        print(bold("THE BIG BANG as the N-1→N transition (per 08.8.12):"))
        print(f"  N-1's D7 Harvest (the Light-establishing octave completes):")
        print(f"    N-1's Significator (the Light-pattern) reaches full crystallization")
        print(f"    N-1's Transformation (D7) fires — the threshold event")
        print(f"    N-1's Choice (D7) — transmit Light as harvest to Octave N")
        print(f"    N-1's Great Way (Octave N's container) ingests the Choice")
        print()
        print(f"  The FIRST Transformation of Octave N = THE BIG BANG:")
        print(f"    Light (consciousness, free vibration) condenses into matter (consciousness, bound vibration)")
        print(f"    Phase-transition energy released (the CMB afterglow)")
        print(f"    The Veil forms at v=1 (the spacetime equilibrium)")
        print(f"    The observable universe IS N-1's Great Way, now physical")
        print()
    
    # Show the Cosmology witness cross-reference
    if args.witness:
        try:
            from lib.witness import WitnessIntegration
            wi = WitnessIntegration()
            print(bold("COSMOLOGY WITNESS cross-reference (per 08.8.10):"))
            for stage_num in range(1, 7):
                xref = wi.cross_reference_stage_with_ontology(stage_num)
                w = xref["witness_description"]
                o = xref["ontology_mapping"]
                print(f"  Stage {stage_num} ({w.get('stage', '?')}): {o.get('octave', '?')}, {o.get('density', 'N/A')}")
            print()
        except Exception as e:
            print(f"  (Witness integration unavailable: {e})")
    
    if args.json:
        lineage_data = get_cross_octave_lineage(depth=ancestry_depth)
        out({"holon_id": args.holon_id, "coordinate": coord.coordinate_label,
             "ancestry": lineage_data, "descent_depth": descent_depth,
             "big_bang": args.big_bang}, as_json=True)
    return 0


# ─── docs: the ontology-as-tool (per 08.8.28) ─────────────────────────────

def cmd_docs(args):
    """The ontology-as-tool — doc navigation + semantic ingestion utilities (per 08.8.28).
    """
    from lib.docs import get_lens_text, list_all_docs, extract_headings, read_doc, find_doc_by_id, get_resolution
    
    if args.lens or (args.resolution == "lens"):
        print(get_lens_text())
        return 0
    
    if args.list:
        docs = list_all_docs()
        print(bold(f"ONTOLOGY DOCS ({len(docs)} total)"))
        print()
        for doc in docs:
            print(f"  {doc['file']:60s} ({doc['lines']:4d} lines) — {doc['title'][:60]}")
        return 0
    
    if args.headings:
        doc_path = find_doc_by_id(args.headings)
        if not doc_path:
            print(red(f"Doc not found: {args.headings}")); return 1
        headings = extract_headings(doc_path, max_level=3)
        print(bold(f"HEADINGS: {doc_path.name}"))
        print()
        for h in headings:
            indent = "  " * (h["level"] - 1)
            print(f"{indent}H{h['level']}: {h['text']} (line {h['line_num']})")
        return 0
    
    if args.read:
        doc_path = find_doc_by_id(args.read)
        if not doc_path:
            print(red(f"Doc not found: {args.read}")); return 1
        content = read_doc(doc_path)
        if args.json:
            out({"file": doc_path.name, "content": content}, as_json=True)
        else:
            print(content)
        return 0
    
    if args.resolution:
        result = get_resolution(args.resolution)
        if args.json:
            out(result, as_json=True)
        else:
            if args.resolution in ("H1", "H1H2", "H1H2H3"):
                print(bold(f"ONTOLOGY AT RESOLUTION: {args.resolution}"))
                print()
                for doc in result["docs"]:
                    print(f"=== {doc['file']} ===")
                    for h in doc["headings"]:
                        indent = "  " * (h["level"] - 1)
                        print(f"{indent}{h['text']}")
                    print()
            elif args.resolution == "summary":
                print(bold(f"ONTOLOGY SUMMARIES ({len(result['docs'])} docs)"))
                print()
                for doc in result["docs"]:
                    print(f"  {doc.get('file', doc.get('id', '?'))}: {doc.get('summary', '?')}")
        return 0
    
    # Default: show the lens
    print(get_lens_text())
    return 0


# ─── theory: the full _THEORY/ navigation (per 08.8.29) ───────────────────

def cmd_theory(args):
    """Full _THEORY/ directory navigation — exposes ALL theoretical foundations as tools.
    
    Per 08.8.29: generalizes holos docs to the FULL _THEORY/ directory, including
    epistemology, ontology, derivative applications, collective interior, stage theory,
    system architecture, and thermodynamic framework. Provides --read <path> so AI
    agents can update/refactor any theoretical doc.
    """
    from lib.paths import find_repo_root
    from lib.docs import extract_headings, get_lens_text
    repo = find_repo_root()
    theory_dir = repo / "_THEORY"
    
    if args.list:
        print(bold(f"_THEORY/ DIRECTORY STRUCTURE"))
        print()
        for subdir in sorted(theory_dir.iterdir()):
            if subdir.is_dir() and not subdir.name.startswith(".") and subdir.name != "99_ARCHIVE":
                md_count = len(list(subdir.rglob("*.md")))
                total_lines = sum(sum(1 for _ in open(f)) for f in subdir.rglob("*.md") if f.is_file())
                print(f"  {subdir.name}/ ({md_count} docs, {total_lines} lines)")
        return 0
    
    if args.read:
        target = theory_dir / args.read
        if not target.exists():
            print(red(f"File not found: {args.read}")); return 1
        with open(target) as f:
            content = f.read()
        if args.json:
            out({"path": args.read, "content": content}, as_json=True)
        else:
            print(content)
        return 0
    
    if args.headings:
        target = theory_dir / args.headings
        if not target.exists():
            print(red(f"File not found: {args.headings}")); return 1
        headings = extract_headings(target, 3)
        print(bold(f"HEADINGS: {args.headings}"))
        print()
        for h in headings:
            indent = "  " * (h["level"] - 1)
            print(f"{indent}H{h['level']}: {h['text']} (line {h['line_num']})")
        return 0
    
    # Subdirectory navigation
    subdir_map = {
        "epistemology": "01_Epistemology",
        "ontology": "02_Ontology",
        "witnesses": "03_Witnesses",
        "applications": "04_Applications",
        "instrumentation": "05_Instrumentation",
    }
    
    for flag, dirname in subdir_map.items():
        if getattr(args, flag, False):
            subdir = theory_dir / dirname
            if not subdir.exists():
                print(red(f"Directory not found: {dirname}")); return 1
            print(bold(f"THEORY: {dirname}/"))
            print()
            for md in sorted(subdir.rglob("*.md")):
                lines = sum(1 for _ in open(md))
                rel = md.relative_to(subdir)
                # Get title
                title = md.stem
                with open(md) as f:
                    for line in f:
                        if line.startswith("# "):
                            title = line[2:].strip()
                            break
                print(f"  {rel} ({lines} lines) — {title[:60]}")
            return 0
    
    # Default: show the Framework Lens
    print(get_lens_text())
    return 0


# ─── lens: the universal R&D lens command (per 08.8.27) ───────────────────

def cmd_lens(args):
    """The universal R&D lens command — shows the framework lens applied to a holon.
    
    Per 08.8.27: this command maps and places everything in the V/C/R/N coordinate
    map of reality. It is the "coordinate map of reality" viewer.
    
    Usage:
        holos lens <id>                         # default: coordinate-map
        holos lens <id> --coordinate-map        # full V × C × R × N profile
        holos lens <id> --archetypes            # 8 archetypal roles' state
        holos lens <id> --axis V                # Verticality profile
        holos lens <id> --axis C                # Collectivity profile
        holos lens <id> --axis R                # Realm-Placement profile
        holos lens <id> --axis N                # Nesting profile
    """
    from lib.holon import Holon
    from lib.frequency import FrequencyCoordinate
    from lib.primal_distortion import query_law_for_density, SUBSTRATE_LAYER_LAW_MAP
    from lib.health import read_health_from_meta, compute_health
    from lib.attractor import AttractorField
    from lib.ray_center import RayCenterState, EnergyRayCenterProfile, compute_ray_center, compute_energy_ray_center_profile
    
    h = Holon(args.holon_id)
    if not h.path:
        print(red(f"Holon not found: {args.holon_id}")); return 1
    
    coord = FrequencyCoordinate.from_meta(h.meta)
    
    # Determine which view to show
    show_coord_map = args.coordinate_map or (not args.archetypes and not args.axis)
    show_archetypes = args.archetypes
    axis = args.axis
    
    if show_coord_map:
        _lens_coordinate_map(args, h, coord)
    elif show_archetypes:
        _lens_archetypes(args, h, coord)
    elif axis:
        _lens_axis(args, h, coord, axis)
    return 0


def _lens_coordinate_map(args, h, coord):
    """Show the full V × C × R × N coordinate map."""
    print(bold(f"COORDINATE MAP (per 08.8 rev 2 — the V/C/R/N lens)"))
    print(f"Holon: {args.holon_id}")
    print()
    
    # V-AXIS (Verticality)
    print(bold(f"V-AXIS (Verticality — consciousness-condensation altitude):"))
    print(f"  Octave: {coord.octave} (the current focal octave)")
    print(f"  Density: D{coord.density} ({coord.ray}-ray)")
    print(f"  Sub-density: S{coord.sub_density}")
    print(f"  Ray: {coord.ray}")
    print(f"  Substrate: {coord.substrate}")
    print(f"  Veil: {coord.veil_status.upper()}")
    law_result = query_law_for_density(coord.density)
    if law_result.law_carried:
        print(f"  Substrate-layer-law: {law_result.law_carried} ({law_result.establishing_octave}'s harvest)")
    else:
        print(f"  Substrate-layer-law: (our octave's contribution)")
    print()
    
    # C-AXIS (Collectivity)
    print(bold(f"C-AXIS (Collectivity — individual↔collective gradient):"))
    print(f"  Collectivity: C{coord.collectivity:.0f} (~{coord.constituent_count} constituents)")
    if coord.is_individual:
        print(f"  Position: individual (C < 1)")
    elif coord.is_collective:
        print(f"  Position: collective (C >= 2)")
    else:
        print(f"  Position: small-group (1 <= C < 2)")
    print()
    
    # R-AXIS (Realm-Placement)
    print(bold(f"R-AXIS (Realm-Placement — within-octave dimensional layer):"))
    print(f"  Current realm: {coord.realm}")
    print(f"  Default realm at D{coord.density}: {coord.default_realm}")
    print(f"  Accessible realms: {', '.join(coord.accessible_realms)}")
    print(f"  Realm-Gate: {'ACTIVE' if coord.veil_status == 'active' else coord.veil_status.upper()}")
    print(f"  Veil: {coord.veil_status.upper()} (gates cross-octave involutionary access)")
    print()
    
    # N-AXIS (Nesting)
    print(bold(f"N-AXIS (Nesting — directional exploration depth):"))
    print(f"  Sub (↓): {coord.density - 1} levels below (D{coord.density-1} through D1 substrate-layers)")
    print(f"  Sup (↑): {7 - coord.density} levels above (D{coord.density+1} through D7 superstrate-layers)")
    print(f"  Substrate-layers carried:")
    for d in range(1, coord.density + 1):
        r = query_law_for_density(d)
        law = r.law_carried if r.law_carried else "(our octave)"
        print(f"    D{d} ({r.ray}-ray): {law} — {r.what_it_carries[:80]}")
    print()
    
    # The archetypal-roles summary
    print(bold(f"ARCHETYPAL ROLES (8 functional roles at this coordinate):"))
    try:
        health = read_health_from_meta(h) or compute_health(h)
        print(f"  M (Matrix): G_z={health.G_z:.1f} — current-state organizer")
        print(f"  P (Potentiator): P_z={health.P_z:.1f} — latent-state generator")
    except:
        print(f"  M (Matrix): [health not computed]")
        print(f"  P (Potentiator): [health not computed]")
    print(f"  C (Catalyst): from Great-Way ({coord.realm} realm)")
    print(f"  E (Experience): integrated state-update")
    print(f"  S (Significator): persistent identity-pattern")
    print(f"  G (Great Way): operating environment")
    print(f"  T (Transformation): threshold restructuring event")
    print(f"  Ch (Choice): directional commitment")
    
    if args.json:
        out({"holon_id": args.holon_id, "coordinate": coord.coordinate_label,
             "V": {"octave": coord.octave, "density": coord.density, "sub_density": coord.sub_density,
                    "ray": coord.ray, "substrate": coord.substrate, "veil_status": coord.veil_status},
             "C": {"collectivity": coord.collectivity, "constituent_count": coord.constituent_count,
                    "is_individual": coord.is_individual, "is_collective": coord.is_collective},
             "R": {"realm": coord.realm, "default_realm": coord.default_realm,
                    "accessible_realms": coord.accessible_realms},
             "N": {"sub_depth": coord.density - 1, "sup_depth": 7 - coord.density}}, as_json=True)


def _lens_archetypes(args, h, coord):
    """Show the 8 archetypal roles' state at this coordinate."""
    print(bold(f"ARCHETYPAL COMPONENT PROFILE (per 08.8.26 + V/C/R/N lens)"))
    print(f"Holon: {args.holon_id}")
    print(f"Coordinate: {coord.verticality} | C{coord.collectivity:.0f} | {coord.realm}")
    print()
    
    try:
        health = read_health_from_meta(h) or compute_health(h)
        gz = health.G_z
        pz = health.P_z
    except:
        gz = 0.0
        pz = 0.0
    
    print(bold(f"LESSER CYCLE (current-stage processing):"))
    print(f"  Matrix (M):        Current-state organizer")
    print(f"                     State: G_z={gz:.1f} ({'optimal' if gz >= 70 else 'sub-optimal' if gz >= 30 else 'distorted'})")
    print(f"  Potentiator (P):   Latent-state generator")
    print(f"                     State: P_z={pz:.1f} ({'optimal' if pz >= 50 else 'low' if pz >= 20 else 'stagnant'})")
    print(f"  Catalyst (C):      Input perturbation from Great-Way")
    print(f"                     Source: {coord.realm} realm (R-axis) + environment (G-axis)")
    print(f"  Experience (E):    Integrated state-update")
    print(f"                     Flow: intra→extra (stored in Significator)")
    print()
    
    print(bold(f"GREATER CYCLE (all-stage trajectory):"))
    print(f"  Significator (S):  Persistent identity-pattern")
    print(f"                     Accumulated from all substrate-layers (D1 through D{coord.density})")
    print(f"  Great Way (G):     Operating environment")
    print(f"                     Realm: {coord.realm} | Collectivity: C{coord.collectivity:.0f}")
    print(f"  Transformation (T): Threshold restructuring event")
    ray = compute_ray_center(h)
    print(f"                     Transmutation phase: {ray.transmutation_phase}")
    print(f"  Choice (Ch):       Directional commitment")
    print(f"                     Polarization: [computed from attractor field]")
    print()
    
    # The energy-ray-center profile
    try:
        profile = compute_energy_ray_center_profile(h)
        print(bold(f"ENERGY-RAY-CENTER PROFILE (per 08.8.22):"))
        print(f"  Primary center: D{profile.primary_center} ({profile.primary_ray})")
        print(f"  Profile: R={profile.red:.2f} O={profile.orange:.2f} Y={profile.yellow:.2f} G={profile.green:.2f} B={profile.blue:.2f} I={profile.indigo:.2f} V={profile.violet:.2f}")
        print(f"  Body complex (Gross): R={profile.body_complex['red']:.2f} O={profile.body_complex['orange']:.2f} Y={profile.body_complex['yellow']:.2f}")
        print(f"  Mind complex (Subtle): G={profile.mind_complex['green']:.2f} B={profile.mind_complex['blue']:.2f}")
        print(f"  Spirit complex (Causal): I={profile.spirit_complex['indigo']:.2f} V={profile.spirit_complex['violet']:.2f}")
    except:
        print(bold(f"ENERGY-RAY-CENTER PROFILE: [not computable]"))
    
    if args.json:
        out({"holon_id": args.holon_id, "coordinate": coord.coordinate_label,
             "health": {"G_z": gz, "P_z": pz},
             "ray_center": ray.to_dict() if ray else None}, as_json=True)


def _lens_axis(args, h, coord, axis):
    """Show a specific axis profile."""
    axis = axis.upper()
    print(bold(f"{axis}-AXIS PROFILE (per 08.8 rev 2)"))
    print(f"Holon: {args.holon_id}")
    print()
    
    if axis == "V":
        print(f"  Verticality: {coord.verticality}")
        print(f"  Octave: {coord.octave}")
        print(f"  Density: D{coord.density} ({coord.ray}-ray)")
        print(f"  Sub-density: S{coord.sub_density}")
        print(f"  Substrate: {coord.substrate}")
        print(f"  Veil: {coord.veil_status}")
        r = query_law_for_density(coord.density)
        print(f"  Law carried: {r.law_carried or '(our octave)'}")
        print(f"  What it carries: {r.what_it_carries}")
    elif axis == "C":
        print(f"  Collectivity: C{coord.collectivity:.0f}")
        print(f"  Constituent count: ~{coord.constituent_count}")
        print(f"  Is individual: {coord.is_individual}")
        print(f"  Is collective: {coord.is_collective}")
    elif axis == "R":
        print(f"  Current realm: {coord.realm}")
        print(f"  Default realm: {coord.default_realm}")
        print(f"  Accessible realms: {', '.join(coord.accessible_realms)}")
        print(f"  Veil status: {coord.veil_status}")
    elif axis == "N":
        print(f"  Sub depth (↓): {coord.density - 1}")
        print(f"  Sup depth (↑): {7 - coord.density}")
        print(f"  Substrate-layers:")
        for d in range(1, coord.density + 1):
            r = query_law_for_density(d)
            print(f"    D{d}: {r.law_carried or '(ours)'} — {r.ray}-ray")
    else:
        print(red(f"Unknown axis: {axis}. Use V, C, R, or N."))
        return 1
    
    if args.json:
        out({"holon_id": args.holon_id, "axis": axis, "coordinate": coord.coordinate_label}, as_json=True)


# ─── aggregate: aggregate holons by criteria (CLI parity with MCP) ────────

def cmd_aggregate(args):
    """Aggregate holons by type-class, scale, or stage."""
    from lib.agent_api import HoloOS
    holo = HoloOS()
    result = holo.aggregate(type_class=args.type_class, scale=args.scale, stage=args.stage)
    if args.json:
        out(result, as_json=True)
    else:
        print(bold(f"Aggregate: {result['total']} holons"))
        for domain, count in result.get("by_domain", {}).items():
            print(f"  {domain}: {count}")
        for h in result.get("holons", [])[:20]:
            print(f"  {h['holon_id']} ({h.get('name', '?')})")
    return 0


# ─── parents: ancestor chain (CLI parity with MCP) ────────────────────────

def cmd_parents(args):
    """Get the ancestor chain for a holon."""
    from lib.agent_api import HoloOS
    holo = HoloOS()
    refs = holo.parents(args.holon_id, depth=args.depth)
    if args.json:
        out([r.to_dict() for r in refs], as_json=True)
    else:
        print(bold(f"Ancestor chain for {args.holon_id} ({len(refs)} ancestors):"))
        for r in refs:
            print(f"  {r.holon_id} ({r.name}) — {r.holon_type} / {r.type_class} [{r.synthesis_status}]")
    return 0


# ─── children: descendants (CLI parity with MCP) ──────────────────────────

def cmd_children(args):
    """Get children of a holon."""
    from lib.agent_api import HoloOS
    holo = HoloOS()
    refs = holo.children(args.holon_id, depth=args.depth)
    if args.json:
        out([r.to_dict() for r in refs], as_json=True)
    else:
        print(bold(f"Children of {args.holon_id} ({len(refs)} children):"))
        for r in refs:
            print(f"  {r.holon_id} ({r.name}) — {r.holon_type} / {r.type_class} [{r.synthesis_status}]")
    return 0


def main():
    p = argparse.ArgumentParser(description="holos — HoloOS CLI")
    p.add_argument("--json", action="store_true", help="Machine-readable JSON output")
    p.add_argument("--dry-run", action="store_true", help="Preview without writing")
    # Global semantics flag (per 08.8.18 J-HUS-2 resolution): opt-in to D3-experiential annotations
    p.add_argument("--d3-annotations", action="store_true",
                   help="Add D3-experiential annotations to output (for accessibility; default: universal terminology only, per Epistemology doc 6)")
    sub = p.add_subparsers(dest="cmd", required=True)

    # init
    sub.add_parser("init", help="Bootstrap repo").set_defaults(func=cmd_init)

    # create-holon
    c = sub.add_parser("create-holon", help="Create a holon (auto-placed by type)")
    c.add_argument("slug")
    c.add_argument("--name", required=True)
    c.add_argument("--type", required=True, help="Type code e.g. T01")
    c.add_argument("--scale", required=True, help="Scale code e.g. S11")
    c.add_argument("--type-name", required=True, dest="type_name")
    c.add_argument("--parent", help="Parent holon_id")
    c.add_argument("--in-quadrant", dest="in_quadrant")
    c.add_argument("--under-dir", dest="under_dir")
    c.add_argument("--force", action="store_true")
    c.add_argument("--compute", action="store_true", help="Auto-compute attractor, health, shadow, ray, specialization after scaffolding")
    # ── New 4-axis coordinate flags (per 08.8.19 Gap 4, 08.8.20) ──
    c.add_argument("--density", type=int, choices=[1,2,3,4,5,6,7],
                   help="Set the holon's densification (D1-D7, VIBGYOR). If provided, uses the new canonical holon ID format: H.{octave}.D{density}.S{sub}.C{coll}.R{realm}.{slug}")
    c.add_argument("--sub-density", type=int, choices=[1,2,3,4,5,6,7], dest="sub_density",
                   help="Set the holon's sub-density (1-7, fractal position within the density). Default: 1")
    c.add_argument("--collectivity", type=float,
                   help="Set the holon's collectivity (log10 of constituent count, e.g. 0=individual, 9=civilization, 13=human body). Default: 0.0")
    c.add_argument("--realm", choices=["Gross", "Subtle", "Causal", "G/S", "S/C", "G/S/C"],
                   help="Set the holon's realm-placement (within-octave dimensional layer). Default: inferred from density")
    c.add_argument("--octave", default="N",
                   help="Set the holon's octave (N-3, N-2, N-1, N, N+1, ...). Default: N (our octave)")
    c.set_defaults(func=cmd_create_holon)

    # apply
    a = sub.add_parser("apply", help="Apply a manifest YAML")
    a.add_argument("manifest")
    a.set_defaults(func=cmd_apply)

    # move
    mv = sub.add_parser("move", help="Move holon to new parent")
    mv.add_argument("holon_id")
    mv.add_argument("new_parent")
    mv.set_defaults(func=cmd_move)

    # delete
    d = sub.add_parser("delete", help="Delete a holon")
    d.add_argument("holon_id")
    d.add_argument("--yes", "-y", action="store_true")
    d.set_defaults(func=cmd_delete)

    # add-aspect
    aa = sub.add_parser("add-aspect", help="Add aspect to holon quadrant")
    aa.add_argument("holon_id")
    aa.add_argument("--aspect", required=True)
    aa.add_argument("--quadrant", default="LR",
                    choices=QUADRANT_NAMES)
    aa.set_defaults(func=cmd_add_aspect)

    # relate
    r = sub.add_parser("relate", help="Add semantic relation between holons")
    r.add_argument("id1")
    r.add_argument("id2")
    r.add_argument("--type", dest="rel_type", default="related",
                   choices=["comparative_pair","manifestation","related",
                            "contrasts_with","influences","influenced_by"])
    r.add_argument("--focus", default="")
    r.set_defaults(func=cmd_relate)

    # query (structural filter)
    q = sub.add_parser("query", help="Filter holons by scale/type/stage")
    q.add_argument("--scale"); q.add_argument("--type")
    q.add_argument("--holon-type", dest="holon_type")
    q.add_argument("--stage"); q.add_argument("--parent")
    q.add_argument("--tier", choices=["first","second","beyond_tier"])
    q.add_argument("--dark-addiction", dest="dark_addiction")
    q.add_argument("--dark-allergy", dest="dark_allergy")
    q.add_argument("--golden-addiction", dest="golden_addiction")
    q.add_argument("--golden-allergy", dest="golden_allergy")
    q.add_argument("--conscious-will", dest="conscious_will")
    q.add_argument("--distortion-mode", dest="distortion_mode")
    q.add_argument("--transition-state", dest="transition_state")
    q.add_argument("--teleological-polarity", dest="teleological_polarity")
    q.add_argument("--drives-momentum", dest="drives_momentum")
    q.add_argument("--qim-s", dest="qim_s", help="Filter by QIM subshell type (s/p/d/f)")
    q.add_argument("--pathology", help="Filter by Goldilocks pathology state (none/isolation/confluence/retroflection/projection)")
    q.add_argument("--scale-transition", dest="scale_transition", help="Filter by scale transition status (stable/valence_sharing/orbital_hybridization/shell_promotion)")
    q.add_argument("--aspect", help="Filter by KB aspect (text search in _kb.yaml)")
    q.add_argument("--lesser-phase", dest="lesser_phase", help="Filter by lesser-cycle phase")
    q.add_argument("--greater-phase", dest="greater_phase", help="Filter by greater-cycle phase")
    q.set_defaults(func=cmd_query)

    # search (full-text across all content)
    sr = sub.add_parser("search", help="Full-text search across all content")
    sr.add_argument("query", help="Search terms")
    sr.add_argument("--limit", type=int, default=20)
    sr.add_argument("--semantic", action="store_true")
    sr.add_argument("--hybrid", action="store_true")
    sr.set_defaults(func=cmd_search)

    um = sub.add_parser("update-meta", help="Perform atomic, deadlock-free metadata updates")
    um.add_argument("holon_id")
    um.add_argument("key")
    um.add_argument("value")
    um.set_defaults(func=cmd_update_meta)

    gp = sub.add_parser("graph", help="Compile holarchical interactive Vis.js HTML and Matplotlib SVG maps")
    gp.add_argument("--html-out", default="_Synthesis/graph.html")
    gp.add_argument("--svg-out", default="_Synthesis/graph.svg")
    gp.set_defaults(func=cmd_graph)

    sub.add_parser("gaps", help="Crawl and audit unpopulated taxonomic stubs").set_defaults(func=cmd_gaps)

    sub.add_parser("explore", help="Interactive TUI: browse and inspect holons").set_defaults(func=cmd_explore)

    cpk = sub.add_parser("context-pack", help="Aggregate multi-scale vertical parent-child contexts")
    cpk.add_argument("holon_id")
    cpk.set_defaults(func=cmd_context_pack)

    vw = sub.add_parser("view", help="View synthesized overviews immediately in the terminal")
    vw.add_argument("holon_id")
    vw.add_argument("--quadrant", choices=QUADRANT_NAMES)
    vw.set_defaults(func=cmd_view)

    # agenda
    ag = sub.add_parser("agenda", help="Prioritized research agenda for a holon")
    ag.add_argument("holon_id")
    ag.add_argument("--branch", action="store_true", help="Recursively aggregate gaps across all sub-holons")
    ag.set_defaults(func=cmd_agenda)

    # brief
    br = sub.add_parser("brief", help="Export research brief from synthesis chain")
    br.add_argument("holon_id")
    br.add_argument("--output", "-o", help="Output file path")
    br.add_argument("--dry-run", action="store_true", help="Preview without writing")
    br.set_defaults(func=cmd_brief)

    # find
    f = sub.add_parser("find", help="Full-text search across holons")
    f.add_argument("term")
    f.set_defaults(func=cmd_find)

    # status / info / list / tree
    sub.add_parser("status", help="System overview").set_defaults(func=cmd_status)
    i = sub.add_parser("info", help="Holon details")
    i.add_argument("holon_id")
    i.set_defaults(func=cmd_info)
    ls = sub.add_parser("list", help="List holons")
    ls.add_argument("--scale"); ls.add_argument("--type")
    ls.set_defaults(func=cmd_list)
    sub.add_parser("tree", help="Holon tree").set_defaults(func=cmd_tree)

    # validate / audit / refresh / check
    sub.add_parser("validate", help="Schema + structure validation").set_defaults(func=cmd_validate)
    sub.add_parser("audit", help="Coverage + manifest").set_defaults(func=cmd_audit)
    sub.add_parser("refresh", help="Recompute IDs + paths").set_defaults(func=cmd_refresh)
    sub.add_parser("check", help="refresh + validate + audit").set_defaults(func=cmd_check)

    # upgrade / upgrade-all
    u = sub.add_parser("upgrade", help="Re-apply template to holon (adds missing)")
    u.add_argument("holon_id")
    u.set_defaults(func=cmd_upgrade)
    sub.add_parser("upgrade-all", help="Upgrade all holons").set_defaults(func=cmd_upgrade_all)

    # template subcommands
    tp = sub.add_parser("template", help="Template management")
    tpsub = tp.add_subparsers(dest="template_cmd", required=True)
    tpsub.add_parser("list").set_defaults(func=cmd_template_list)
    ts = tpsub.add_parser("show"); ts.add_argument("name"); ts.set_defaults(func=cmd_template_show)
    td = tpsub.add_parser("diff"); td.add_argument("holon_id"); td.set_defaults(func=cmd_template_diff)

    # plugin subcommands
    pl = sub.add_parser("plugin", help="Manage framework plugins")
    plsub = pl.add_subparsers(dest="plugin_cmd", required=True)
    plsub.add_parser("list", help="List registered plugins").set_defaults(func=cmd_plugin_list)
    pi = plsub.add_parser("info", help="Show plugin details")
    pi.add_argument("plugin_id")
    pi.set_defaults(func=cmd_plugin_info)
    pe = plsub.add_parser("enable", help="Enable a plugin on a holon")
    pe.add_argument("holon_id")
    pe.add_argument("plugin_id")
    pe.set_defaults(func=cmd_plugin_enable)
    pd = plsub.add_parser("disable", help="Disable a plugin on a holon")
    pd.add_argument("holon_id")
    pd.add_argument("plugin_id")
    pd.set_defaults(func=cmd_plugin_disable)

    # scaffold subcommands (position, octave levels)
    scf = sub.add_parser("scaffold", help="Scaffold holon structures (position, octaves)")
    scfsub = scf.add_subparsers(dest="scaffold_cmd", required=True)

    sp = scfsub.add_parser("position", help="Scaffold a holon at a specific ontological position")
    sp.add_argument("--ul", required=True, help="UL coordinate (e.g. '03', '-01')")
    sp.add_argument("--ur", required=True, help="UR coordinate")
    sp.add_argument("--ll", required=True, help="LL coordinate")
    sp.add_argument("--lr", required=True, help="LR coordinate")
    sp.add_argument("--name", required=True, help="Human-readable name")
    sp.add_argument("--slug", required=True, help="URL-safe slug")
    sp.add_argument("--octave-id", help="Octave identifier (causal, subtle, gross)")
    sp.add_argument("--octave-level", type=int, help="Octave level (1-19)")
    sp.add_argument("--parent", help="Parent holon ID (e.g. H.S00.T00.subtle-realm)")
    sp.add_argument("--holon-type", default="concept", help="Holon type (default: concept)")
    sp.add_argument("--type-code", default="T00", help="Type code (default: T00)")
    sp.add_argument("--dry-run", action="store_true", help="Preview without writing")
    sp.set_defaults(func=cmd_scaffold_position)

    so = scfsub.add_parser("octave", help="Scaffold octave sub-levels within a primordial realm")
    so.add_argument("octave", nargs="?", default="list",
                    help="Octave code: CO, LO, LiO, SO, GO — or 'all' for every registered octave, or 'list' (default) to show available")
    so.add_argument("--dry-run", action="store_true", help="Preview without writing")
    so.set_defaults(func=cmd_scaffold_octave)

    # vault subcommands
    vt = sub.add_parser("vault", help="Manage vault (HOLOS_VAULT directory)")
    vtsub = vt.add_subparsers(dest="vault_cmd", required=True)
    vi = vtsub.add_parser("init", help="Initialize a clean vault with primordial ontological chain")
    vi.add_argument("--dry-run", action="store_true", help="Preview without writing")
    vi.set_defaults(func=cmd_vault_init)

    # import-content / port-theory
    ic = sub.add_parser("import-content", help="Import files into holon")
    ic.add_argument("--holon-id", required=True, dest="holon_id")
    ic.add_argument("--source", required=True)
    ic.add_argument("--quadrant"); ic.add_argument("--aspect")
    ic.add_argument("--into-evidence", dest="into_evidence")
    ic.add_argument("--into-dir", dest="into_dir")
    ic.set_defaults(func=cmd_import_content)

    pt = sub.add_parser("port-theory", help="Port files into _THEORY/")
    pt.add_argument("--source", required=True)
    pt.add_argument("--into", required=True)
    pt.set_defaults(func=cmd_port_theory)

    # ingest
    ig = sub.add_parser("ingest", help="Ingest a source file/URL into holon _Evidence/")
    ig.add_argument("--holon-id", required=True, dest="holon_id")
    ig.add_argument("--source", required=True)
    ig.add_argument("--ev-type", dest="ev_type", default="Primary",
                    choices=["Primary", "Secondary", "Datasets", "AI_Generated", "Images"])
    ig.add_argument("--quadrant", choices=QUADRANT_NAMES)
    ig.add_argument("--aspect")
    ig.add_argument("--note")
    ig.set_defaults(func=cmd_ingest)

    # ingest-batch
    ib = sub.add_parser("ingest-batch", help="Ingest a directory of source files into a holon _Evidence/")
    ib.add_argument("--dir", required=True)
    ib.add_argument("--holon-id", required=True, dest="holon_id")
    ib.add_argument("--ev-type", dest="ev_type", default="Primary",
                    choices=["Primary", "Secondary", "Datasets", "AI_Generated", "Images"])
    ib.add_argument("--quadrant", choices=QUADRANT_NAMES)
    ib.add_argument("--aspect")
    ib.add_argument("--note")
    ib.set_defaults(func=cmd_ingest_batch)

    # stage
    stg = sub.add_parser("stage", help="Stage a file for evidence ingestion")
    stg.add_argument("holon_id")
    stg.add_argument("source", help="Path to the source file to stage")
    stg.set_defaults(func=cmd_stage)

    # stage-list
    sl = sub.add_parser("stage-list", help="List staged files for a holon")
    sl.add_argument("holon_id")
    sl.set_defaults(func=cmd_stage_list)

    # stage-promote
    sp = sub.add_parser("stage-promote", help="Promote a staged file to a specific _Evidence/ subdirectory")
    sp.add_argument("holon_id")
    sp.add_argument("filename", help="Filename in the staging directory")
    sp.add_argument("--ev-type", required=True, choices=["Primary", "Secondary", "AI_Generated", "Datasets", "Images"], help="Target evidence type directory")
    sp.set_defaults(func=cmd_stage_promote)

    # validate-meta
    vm = sub.add_parser("validate-meta", help="Load any _meta.yaml and validate against the schema")
    vm.add_argument("path")
    vm.set_defaults(func=cmd_validate_meta)

    # diff
    df = sub.add_parser("diff", help="Compare holon _meta.yaml (VCS, cross-holon, or baseline)")
    df.add_argument("holon_id", nargs="?", help="Holon ID for VCS/baseline diff")
    df.add_argument("--cross", nargs=2, metavar=("ID1", "ID2"), help="Compare two holons cross-holon")
    df.add_argument("--global-gaps", action="store_true", dest="global_gaps", help="Show fields undetermined across ALL holons")
    df.add_argument("--baseline", action="store_true", help="Compare against stage peer baseline")
    df.add_argument("--json", action="store_true")
    df.set_defaults(func=cmd_diff)


    # infer-state
    ist = sub.add_parser("infer-state", help="Infer cycle state from _meta.yaml field heuristics")
    ist.add_argument("holon_id", nargs="?", help="Holon ID (omit with --all)")
    ist.add_argument("--all", action="store_true", help="Run inference on all holons")
    ist.add_argument("--dry-run", action="store_true", help="Preview changes without writing")
    ist.add_argument("--json", action="store_true")
    ist.set_defaults(func=cmd_infer_state)

    # cache
    ca = sub.add_parser("cache", help="Manage persistent holon tree cache")
    ca.add_argument("--status", action="store_true", help="Show cache status")
    ca.add_argument("--clear", action="store_true", help="Clear the cache")
    ca.add_argument("--rebuild", action="store_true", help="Rebuild the cache from disk")
    ca.set_defaults(func=cmd_cache)

    # check-structural
    cs = sub.add_parser("check-structural",
                        help="Run cross-holon structural validation checks")
    cs.add_argument("--json", action="store_true")
    cs.set_defaults(func=cmd_check_structural)

    # cascade
    cascade = sub.add_parser("cascade", help="Cascade operations (reparent, delete, propagate)")
    cascsub = cascade.add_subparsers(dest="cascade_cmd", required=True)
    cr = cascsub.add_parser("reparent", help="Reparent a holon to a new parent")
    cr.add_argument("holon_id", help="Holon to reparent")
    cr.add_argument("new_parent", help="New parent holon ID")
    cr.add_argument("--dry-run", action="store_true")
    cr.add_argument("--json", action="store_true")
    cr.set_defaults(func=cmd_cascade)
    cd = cascsub.add_parser("delete", help="Delete (archive) a holon")
    cd.add_argument("holon_id", help="Holon to delete")
    cd.add_argument("--dry-run", action="store_true")
    cd.add_argument("--json", action="store_true")
    cd.set_defaults(func=cmd_cascade)
    cp = cascsub.add_parser("propagate", help="Propagate a field value to a holon and its descendants")
    cp.add_argument("holon_id", help="Root holon ID")
    cp.add_argument("--field", required=True, help="Dotted field path (e.g. drives_and_shadows.drives.momentum)")
    cp.add_argument("--value", required=True, help="Value to set on undetermined fields")
    cp.add_argument("--dry-run", action="store_true")
    cp.add_argument("--json", action="store_true")
    cp.set_defaults(func=cmd_cascade)

    # theater-link
    tl = sub.add_parser("theater-link", help="Create theater manifestation under a parent holon")
    tl.add_argument("canonical_id", help="Canonical theater holon_id (e.g. H.S60.T16.climate-crisis)")
    tl.add_argument("parent_id", help="Parent holon_id to manifest under")
    tl.add_argument("--slug")
    tl.add_argument("--name")
    tl.set_defaults(func=cmd_theater_link)

    # migrate
    mg = sub.add_parser("migrate", help="Migrate layout (v3→v4) or schema (v4→v5 archetypal_mind)")
    mg.add_argument("migration_target", nargs="?", default="v3-to-v4",
                    choices=["v3-to-v4", "v4-to-v5", "v3-1", "v3-1-full"],
                    help="Migration target: 'v3-to-v4' (dir layout), 'v4-to-v5' (schema), 'v3-1' (edges parent), or 'v3-1-full' (full edges from relations)")
    mg.add_argument("--dry-run", action="store_true", help="Preview changes without writing")
    mg.add_argument("--remove-old-blocks", action="store_true",
                    help="(v4-to-v5 only) Remove old flat blocks after migration")
    mg.set_defaults(func=cmd_migrate)

    # state
    st = sub.add_parser("state", help="Show current lesser/greater cycle phase for a holon")
    st.add_argument("holon_id")
    st.add_argument("--collapsed", action="store_true", help="Show collapsed quadrant placement view")
    st.set_defaults(func=cmd_state)

    # goldilocks (v4.0+)
    gk = sub.add_parser("goldilocks", help="Show v4.0+ QIM and Goldilocks Zone state for a holon")
    gk.add_argument("holon_id")
    gk.set_defaults(func=cmd_goldilocks)

    # metrics (canonical four-drive computation)
    mt = sub.add_parser("metrics", help="Compute canonical four-drive metrics (G_z, P_z, A_z, C_z)")
    mt.add_argument("holon_id")
    mt.set_defaults(func=cmd_metrics)

    # metrics-batch (dashboard across all holons)
    mtb = sub.add_parser("metrics-batch", help="Compute metrics dashboard across all holons")
    mtb.add_argument("--json", action="store_true")
    mtb.set_defaults(func=cmd_metrics_batch)

    # ontology (ontological position and coordinate system)
    ont = sub.add_parser("ontology", help="Show ontological position and coordinate system")
    ontsub = ont.add_subparsers(dest="ontology_cmd", required=True)
    ont_show = ontsub.add_parser("show", help="Show holon ontological position")
    ont_show.add_argument("holon_id")
    ont_show.add_argument("--json", action="store_true")
    ont_show.set_defaults(func=cmd_ontology_show)

    # evidence (manage holon evidence)
    ev = sub.add_parser("evidence", help="Manage holon evidence")
    evsub = ev.add_subparsers(dest="evidence_cmd", required=True)
    ev_list = evsub.add_parser("list", help="List evidence files")
    ev_list.add_argument("holon_id")
    ev_list.add_argument("--json", action="store_true")
    ev_list.set_defaults(func=cmd_evidence_list)

    # transition
    tr = sub.add_parser("transition", help="Execute a cycle phase transition")
    tr.add_argument("holon_id")
    tr.add_argument("--cycle", required=True, choices=["lesser", "greater"])
    tr.add_argument("--to", required=True, dest="to", metavar="PHASE")
    tr.add_argument("--reason", default="", help="Human-readable reason for this transition")
    tr.add_argument("--dry-run", action="store_true")
    tr.set_defaults(func=cmd_transition)

    # timeline
    tl2 = sub.add_parser("timeline", help="Show _TIMELINE.yaml events and phase-change history for a holon")
    tl2.add_argument("holon_id")
    tl2.add_argument("--cycle", default="lesser", choices=["lesser", "greater"],
                     help="Show phase-change history for this cycle (default: lesser)")
    tl2.add_argument("--events", action="store_true",
                     help="Show _TIMELINE.yaml chronological events instead of phase history")
    tl2.add_argument("--json", action="store_true")
    tl2.add_argument("--at", type=str, metavar="DATE",
                     help="Show timeline snapshot at a specific date (YYYY-MM-DD)")
    tl2.add_argument("--range", nargs=2, metavar=("START", "END"),
                     help="Show events in a date range (2 args: YYYY-MM-DD YYYY-MM-DD)")
    tl2.add_argument("--sub-holons", action="store_true", dest="sub_holons",
                     help="Show merged sub-holon sources from recursive compilation")
    tl2.add_argument("--evolve", nargs=2, metavar=("START", "END"),
                     help="Show evolution trend analysis for a date range")
    tl2.set_defaults(func=cmd_timeline)

    # compile-timeline
    ctl = sub.add_parser("compile-timeline",
                         help="Sync _TIMELINE.yaml into _meta.yaml temporal block")
    ctl.add_argument("holon_id", nargs="?", help="Specific holon (omit for all)")
    ctl.add_argument("--dry-run", action="store_true", help="Preview changes without writing")
    ctl.add_argument("--depth", type=int, default=0,
                     help="Recursive compilation depth (0 = off)")
    ctl.add_argument("--force", action="store_true",
                     help="Force recompilation even if up-to-date")
    ctl.set_defaults(func=cmd_compile_timeline)

    # synthesize
    sy = sub.add_parser("synthesize", help="Generate synthesis prompt for AI agent execution")
    sy.add_argument("--holon-id", dest="holon_id", help="Holon ID (required for most layers)")
    sy.add_argument("--layer", required=True,
                    choices=["stage", "aspect", "quadrant", "holon", "root",
                             "compare", "aggregate", "theater", "stage-slice",
                             "catalyst", "shadow", "drives", "great-way", "transformation", "polarity",
                             "unified-understanding",
                             "cross-domain", "state-transition", "archetypal-coherence"])
    sy.add_argument("--quadrant", choices=QUADRANT_NAMES)
    sy.add_argument("--aspect")
    sy.add_argument("--stage", help="Stage code e.g. L4")
    sy.add_argument("--compare-with", dest="compare_with", help="Second holon_id for compare layer")
    sy.add_argument("--holon-type", dest="holon_type", help="Holon type for stage-slice layer")
    sy.add_argument("--force", action="store_true", help="Skip readiness check")
    sy.add_argument("--yes", "-y", action="store_true", help="Auto-confirm readiness warning")
    sy.set_defaults(func=cmd_synthesize)

    # readiness
    rd = sub.add_parser("readiness", help="Show synthesis readiness dashboard")
    rd.add_argument("holon_id", nargs="?", help="Specific holon (omit for all holons)")
    rd.set_defaults(func=cmd_readiness)

    # taxonomy / lint
    sub.add_parser("taxonomy", help="Show codes").set_defaults(func=cmd_taxonomy)
    lnp = sub.add_parser("lint", help="Lint markdown docs")
    lnp.add_argument("path", nargs="?")
    lnp.set_defaults(func=cmd_lint)

    # prompts
    pr = sub.add_parser("prompts", help="List pending *.prompt.md synthesis prompts")
    pr.add_argument("holon_id", nargs="?", help="Filter by holon ID or path fragment")
    pr.set_defaults(func=cmd_prompts)

    # ── Pillar 4: bridges / motifs ─────────────────────────────
    bd = sub.add_parser("bridge", help="Add typed bridge between holons")
    bd.add_argument("source", help="Source holon ID")
    bd.add_argument("target", help="Target holon ID (or motif slug)")
    bd.add_argument("--type", required=True, help="Bridge type (run 'holos bridge-types' to list)")
    bd.add_argument("--motif", help="Motif holon ID (for archetypal_motif bridges)")
    bd.add_argument("--strength", default="medium", choices=["low", "medium", "high"], help="Isomorphism strength")
    bd.add_argument("--preserved", help="What is preserved across the bridge")
    bd.add_argument("--transformed", help="What is transformed across the bridge")
    bd.add_argument("--confidence", type=float, default=0.5, help="Confidence 0.0-1.0")
    bd.add_argument("--established-by", default="ai-draft", choices=["ai-draft", "reviewed", "cross-validated", "published"])
    bd.set_defaults(func=cmd_bridge)

    bdl = sub.add_parser("bridge-list", help="List bridges (optionally filtered)")
    bdl.add_argument("holon_id", nargs="?", help="Filter by source holon")
    bdl.add_argument("--type", help="Filter by bridge type")
    bdl.set_defaults(func=cmd_bridge_list)

    mt = sub.add_parser("motif", help="Manage cross-domain motifs (T36)")
    mtsub = mt.add_subparsers(dest="motif_cmd", required=True)
    mtsub.add_parser("list", help="List all motifs").set_defaults(func=cmd_motif_list)
    ms = mtsub.add_parser("show", help="Show motif details + instances")
    ms.add_argument("motif_id")
    ms.set_defaults(func=cmd_motif_show)
    mi = mtsub.add_parser("instantiate", help="Mark a holon as an instance of a motif")
    mi.add_argument("motif_id")
    mi.add_argument("holon_id")
    mi.add_argument("--confidence", type=float, default=0.5)
    mi.add_argument("--preserved")
    mi.add_argument("--transformed")
    mi.set_defaults(func=cmd_motif_instantiate)
    mtsub.add_parser("seed", help="Scaffold all 11 seed motifs into _CREATION/XO/motifs/").set_defaults(func=cmd_motif_seed)
    mtsub.add_parser("emerging", help="List ai-draft bridges awaiting review").set_defaults(func=cmd_motif_emerging)

    # ── Pillar 5: kb / provenance ──────────────────────────────
    kb = sub.add_parser("kb", help="Research-state (_kb.yaml) operations")
    kbsub = kb.add_subparsers(dest="kb_cmd", required=True)
    ks = kbsub.add_parser("show", help="Show _kb.yaml for a holon")
    ks.add_argument("holon_id")
    ks.set_defaults(func=cmd_kb_show)
    ki = kbsub.add_parser("init", help="Create empty _kb.yaml")
    ki.add_argument("holon_id")
    ki.add_argument("--agent", default="cli:user")
    ki.add_argument("--force", action="store_true")
    ki.set_defaults(func=cmd_kb_init)
    ksp = kbsub.add_parser("split", help="Split legacy _meta.yaml into intrinsic + _kb")
    ksp.add_argument("holon_id", nargs="?", help="Holon to split (omit for all)")
    ksp.add_argument("--agent", default="cli:user")
    ksp.add_argument("--force", action="store_true")
    ksp.set_defaults(func=cmd_kb_split)
    ke = kbsub.add_parser("event", help="Append a provenance event")
    ke.add_argument("holon_id")
    ke.add_argument("--agent", required=True)
    ke.add_argument("--action", required=True)
    ke.add_argument("--target", required=True)
    ke.add_argument("--status")
    ke.add_argument("--based-on", help="Comma-separated list of evidence paths")
    ke.add_argument("--layer")
    ke.set_defaults(func=cmd_kb_event)
    kr = kbsub.add_parser("reconcile", help="Merge two divergent _kb.yaml files")
    kr.add_argument("kb_a")
    kr.add_argument("kb_b")
    kr.add_argument("--output", "-o")
    kr.set_defaults(func=cmd_kb_reconcile)

    pv = sub.add_parser("provenance", help="Filter _kb_events.jsonl for a holon")
    pv.add_argument("holon_id")
    pv.add_argument("--since", help="ISO date filter (e.g. 2026-05-01)")
    pv.add_argument("--evidence", help="Filter to events touching this evidence path")
    pv.add_argument("--agent-filter", help="Filter by agent name")
    pv.add_argument("--action", help="Filter by action verb")
    pv.set_defaults(func=cmd_provenance)

    # ── Developmental Axes ──────────────────────────────────────
    ax = sub.add_parser("axis", help="List developmental axes")
    ax.add_argument("--json", action="store_true")
    ax.set_defaults(func=cmd_axis)

    ln = sub.add_parser("line", help="Show axis stage lineage")
    ln.add_argument("axis", help="Axis ID (e.g. 'values' or 'cognitive')")
    ln.add_argument("--json", action="store_true")
    ln.set_defaults(func=cmd_line)

    rs = sub.add_parser("resonate", help="Show cross-axis resonance table")
    rs.add_argument("--json", action="store_true")
    rs.set_defaults(func=cmd_resonate)

    # ── Motif create ────────────────────────────────────────────
    mc = mtsub.add_parser("create", help="CLI-guided motif creation")
    mc.add_argument("--json", action="store_true")
    mc.set_defaults(func=cmd_motif_create)

    # ── KB elevate ──────────────────────────────────────────────
    kelev = kbsub.add_parser("elevate", help="Promote ai-synthesized KB to reviewed")
    kelev.add_argument("holon_id")
    kelev.add_argument("--json", action="store_true")
    kelev.add_argument("--agent", default="cli:user")
    kelev.set_defaults(func=cmd_kb_elevate)

    # ── Investigation ───────────────────────────────────────────
    inv = sub.add_parser("investigation", help="Manage research investigations")
    invsub = inv.add_subparsers(dest="investigation_cmd", required=True)
    invsub.add_parser("list", help="List investigations").set_defaults(func=cmd_investigation)
    ic = invsub.add_parser("create", help="Create a new investigation")
    ic.add_argument("--force", action="store_true")
    ic.set_defaults(func=cmd_investigation)
    ish = invsub.add_parser("show", help="Show an investigation")
    ish.add_argument("slug")
    ish.add_argument("--json", action="store_true")
    ish.set_defaults(func=cmd_investigation)

    # ── Research Center ─────────────────────────────────────────
    rsc = sub.add_parser("research", help="Research center gateway")
    rsc.add_argument("--json", action="store_true")
    rsc.set_defaults(func=cmd_research)

    # ── joints (open-joints kanban — per 08.8.33 §4.3) ─────────
    jts = sub.add_parser("joints", help="Open-joints kanban — track R&D open joints with status, tags, linked holons, priority")
    jtsub = jts.add_subparsers(dest="joints_cmd", required=False)
    # default: board
    jts.add_argument("--json", action="store_true")
    # list
    jl = jtsub.add_parser("list", help="List joints (with optional filters)")
    jl.add_argument("--status", choices=["OPEN", "IN PROGRESS", "PARTIALLY RESOLVED", "RESOLVED", "SUPERSEDED"])
    jl.add_argument("--series", help="Filter by series (e.g., J-STRAT, J-WIT)")
    jl.add_argument("--tag", help="Filter by tag")
    jl.add_argument("--priority", choices=["HIGH", "MEDIUM", "LOW"])
    jl.add_argument("--holon", dest="holon", help="Filter by linked holon ID")
    jl.add_argument("--verbose", "-v", action="store_true", help="Show full details")
    jl.add_argument("--json", action="store_true")
    # show
    jsh = jtsub.add_parser("show", help="Show a single joint in detail")
    jsh.add_argument("joint_id")
    jsh.add_argument("--json", action="store_true")
    # stats
    jtsub.add_parser("stats", help="Show summary statistics").add_argument("--json", action="store_true")
    # tag
    jt = jtsub.add_parser("tag", help="Add a tag to a joint")
    jt.add_argument("joint_id")
    jt.add_argument("tag")
    # untag
    jut = jtsub.add_parser("untag", help="Remove a tag from a joint")
    jut.add_argument("joint_id")
    jut.add_argument("tag")
    # link
    jl_ = jtsub.add_parser("link", help="Link a joint to a holon in the KB")
    jl_.add_argument("joint_id")
    jl_.add_argument("holon_id")
    # unlink
    jul = jtsub.add_parser("unlink", help="Unlink a joint from a holon")
    jul.add_argument("joint_id")
    jul.add_argument("holon_id")
    # same-as
    jsa = jtsub.add_parser("same-as", help="Mark two joints as same-as each other (mutual)")
    jsa.add_argument("joint_id")
    jsa.add_argument("other_id")
    # by-tag
    jtsub.add_parser("by-tag", help="Show joints grouped by tag").add_argument("--json", action="store_true")
    # by-holon
    jtsub.add_parser("by-holon", help="Show joints grouped by linked holon").add_argument("--json", action="store_true")
    jts.set_defaults(func=cmd_joints)

    # ── theory-docs (per the _THEORY doc schema pass, 2026-07-04) ──
    tdr = sub.add_parser("theory-docs", help="_THEORY/ doc management — list, show, validate, lint, fix (the canonical AI-agent interface)")
    tdrsub = tdr.add_subparsers(dest="theory_docs_cmd", required=False)
    # default: stats
    tdr.add_argument("--json", action="store_true")
    # list
    tdl = tdrsub.add_parser("list", help="List _THEORY/ docs (with optional filters)")
    tdl.add_argument("--realm", help="Filter by realm (epistemology, ontological_architecture, witness, applications, instrumentation, archive)")
    tdl.add_argument("--subdir", help="Filter by subdir (e.g., 02_Ontology)")
    tdl.add_argument("--status", help="Filter by synthesis_status")
    tdl.add_argument("--tag", help="Filter by tag")
    tdl.add_argument("--verbose", "-v", action="store_true")
    tdl.add_argument("--json", action="store_true")
    # show
    tds = tdrsub.add_parser("show", help="Show a single doc in detail")
    tds.add_argument("path", help="Relative path (e.g., '02_Ontology/00.md')")
    tds.add_argument("--json", action="store_true")
    # validate
    tdv = tdrsub.add_parser("validate", help="Validate doc(s) against the theory_doc.schema.json")
    tdv.add_argument("path", nargs="?", help="Relative path (omit to validate all)")
    tdv.add_argument("--json", action="store_true")
    # lint
    tdl2 = tdrsub.add_parser("lint", help="Lint doc(s) for structural issues")
    tdl2.add_argument("path", nargs="?", help="Relative path (omit to lint all)")
    tdl2.add_argument("--json", action="store_true")
    # fix
    tdf = tdrsub.add_parser("fix", help="Auto-fix common frontmatter issues (realm, scope_notice, generated_at)")
    tdf.add_argument("path", nargs="?", help="Relative path (omit to fix all)")
    tdf.add_argument("--dry-run", action="store_true", help="Preview fixes without writing")
    tdf.add_argument("--json", action="store_true")
    # tree (graphical — per 08.8.34 §4)
    tdt = tdrsub.add_parser("tree", help="Show the _THEORY/ doc-holon tree (subdir → docs)")
    tdt.add_argument("--json", action="store_true")
    # lineage (graphical — per 08.8.34 §4)
    tdl3 = tdrsub.add_parser("lineage", help="Show the derivation lineage for a doc (back to the trusted anchor)")
    tdl3.add_argument("path", help="Relative path or doc_id")
    tdl3.add_argument("--descendants", action="store_true", help="Show descendants instead of ancestors")
    tdl3.add_argument("--json", action="store_true")
    # subgraph (graphical — per 08.8.34 §4)
    tdsg = tdrsub.add_parser("subgraph", help="Show the doc's neighborhood (all docs within N hops)")
    tdsg.add_argument("path", help="Relative path or doc_id")
    tdsg.add_argument("--depth", type=int, default=2, help="The hop depth (default: 2)")
    tdsg.add_argument("--json", action="store_true")
    # graph (graphical — per 08.8.34 §4)
    tdg = tdrsub.add_parser("graph", help="Show the full doc-holon typed-edge graph")
    tdg.add_argument("--filter", choices=["red-team"], help="Filter: 'red-team' shows only thesis/antithesis pairs")
    tdg.add_argument("--json", action="store_true")
    tdr.set_defaults(func=cmd_theory_docs)

    # ── archetypes (per 08.8.41) ────────────────────────────────
    arc = sub.add_parser("archetypes", help="The 22-archetype navigator — interactive 7×3 grid + the Choice")
    arcsub = arc.add_subparsers(dest="archetypes_cmd", required=False)
    arc.add_argument("--json", action="store_true")
    # show
    ars = arcsub.add_parser("show", help="Full detail for one archetype (1-22)")
    ars.add_argument("number", type=int, help="Archetype number (1-22)")
    ars.add_argument("--json", action="store_true")
    # vertical
    arv = arcsub.add_parser("vertical", help="The 3 complex-specific variants for a role")
    arv.add_argument("role", choices=["M", "P", "C", "E", "S", "T", "G", "Ch"], help="Functional role")
    arv.add_argument("--json", action="store_true")
    # complex
    arcx = arcsub.add_parser("complex", help="All 7 archetypes in a complex")
    arcx.add_argument("complex_name", choices=["mind", "body", "spirit"], help="Complex name")
    arcx.add_argument("--json", action="store_true")
    # grid
    arcsub.add_parser("grid", help="The full 7×3 grid + the Choice").add_argument("--json", action="store_true")
    # protocol
    arcsub.add_parser("protocol", help="The 5-phase → archetype-activation mapping").add_argument("--json", action="store_true")
    # couplings
    arcsub.add_parser("couplings", help="The bidirectional Mind↔Body↔Spirit edges").add_argument("--json", action="store_true")
    # list
    arcsub.add_parser("list", help="List all 22 archetypes (brief)").add_argument("--json", action="store_true")
    arc.set_defaults(func=cmd_archetypes)

    # ── file (the filesystem-replacement layer) ───────────────
    fil = sub.add_parser("file", help="File operations — the filesystem replacement for AI agents (sandboxed to _THEORY/ and _CREATION/)")
    filsub = fil.add_subparsers(dest="file_cmd", required=False)
    fil.add_argument("--json", action="store_true")
    # view
    flv = filsub.add_parser("view", help="Read a file's content")
    flv.add_argument("path", help="The file's relative path (e.g., '02_Ontology/00.md')")
    flv.add_argument("--start", type=int, help="Start line (0-indexed)")
    flv.add_argument("--end", type=int, help="End line (0-indexed)")
    flv.add_argument("--json", action="store_true")
    # list
    fll = filsub.add_parser("list", help="List files in a directory")
    fll.add_argument("dir", nargs="?", default="", help="The directory (default: all sandboxes)")
    fll.add_argument("--pattern", default="*.md", help="Glob pattern (default: *.md)")
    fll.add_argument("--json", action="store_true")
    # search
    fls = filsub.add_parser("search", help="Search for text in files")
    fls.add_argument("query", help="The text to search for")
    fls.add_argument("dir", nargs="?", default="", help="The directory to search in")
    fls.add_argument("--max", type=int, default=50, help="Max results")
    fls.add_argument("--json", action="store_true")
    # create
    flc = filsub.add_parser("create", help="Create a new file")
    flc.add_argument("path", help="The file's relative path")
    flc.add_argument("--content", help="The file content (for inline text)")
    flc.add_argument("--overwrite", action="store_true", help="Overwrite if exists")
    flc.add_argument("--json", action="store_true")
    # edit
    fle = filsub.add_parser("edit", help="Edit a file (find-and-replace)")
    fle.add_argument("path", help="The file's relative path")
    fle.add_argument("--old", dest="old_str", required=True, help="The string to find")
    fle.add_argument("--new", dest="new_str", required=True, help="The replacement string")
    fle.add_argument("--all", action="store_true", help="Replace all occurrences")
    fle.add_argument("--json", action="store_true")
    # multi-edit
    flm = filsub.add_parser("multi-edit", help="Apply multiple edits to a file")
    flm.add_argument("path", help="The file's relative path")
    flm.add_argument("--edits", required=True, help="JSON array of {old_str, new_str, replace_all?}")
    flm.add_argument("--json", action="store_true")
    # append
    fla = filsub.add_parser("append", help="Append content to a file")
    fla.add_argument("path", help="The file's relative path")
    fla.add_argument("--content", required=True, help="The content to append")
    fla.add_argument("--json", action="store_true")
    # move
    flmv = filsub.add_parser("move", help="Move/rename a file")
    flmv.add_argument("old_path", help="The current path")
    flmv.add_argument("new_path", help="The new path")
    flmv.add_argument("--json", action="store_true")
    # delete
    fld = filsub.add_parser("delete", help="Delete a file")
    fld.add_argument("path", help="The file's relative path")
    fld.add_argument("--confirm", action="store_true", help="Must be set to actually delete")
    fld.add_argument("--json", action="store_true")
    # exists
    flx = filsub.add_parser("exists", help="Check if a file exists")
    flx.add_argument("path", help="The file's relative path")
    flx.add_argument("--json", action="store_true")
    fil.set_defaults(func=cmd_file)

    # ── catalyst (per 08.8.39 — J-RND-1) ───────────────────────
    cat = sub.add_parser("catalyst", help="Record and track incoming catalysts through the 5-phase R&D protocol")
    cat.add_argument("--intake", metavar="DESC", help="Record a new catalyst with this description")
    cat.add_argument("--source", help="The catalyst's source (default: user)")
    cat.add_argument("--type", choices=["user-prompt","witness-upload","empirical-observation","cross-tradition-import","red-team-correction","framework-evolution"], help="The catalyst type")
    cat.add_argument("--list", action="store_true", help="List all catalysts")
    cat.add_argument("--show", metavar="ID", help="Show one catalyst in detail")
    cat.add_argument("--resolve", metavar="ID", help="Resolve a catalyst")
    cat.add_argument("--experience", metavar="TEXT", help="What was learned (for --resolve)")
    cat.add_argument("--json", action="store_true")
    cat.set_defaults(func=cmd_catalyst)

    # ── optimize (per 08.8.39 — J-RND-2) ───────────────────────
    opt = sub.add_parser("optimize", help="Run the 5-phase optimization protocol on a doc or holon")
    opt.add_argument("--doc", metavar="PATH", help="The doc's relative path (e.g., '02_Ontology/00.md')")
    opt.add_argument("--holon", metavar="ID", help="The holon's ID")
    opt.add_argument("--json", action="store_true")
    opt.set_defaults(func=cmd_optimize)

    # ── normalize-ids ───────────────────────────────────────────
    ni = sub.add_parser("normalize-ids", help="Migrate legacy quadrant-format IDs to canonical T-code format")
    ni.add_argument("--dry-run", action="store_true", help="Preview changes without writing")
    ni.set_defaults(func=cmd_normalize_ids)

    # ── state-init ──────────────────────────────────────────────
    si = sub.add_parser("state-init", help="Initialize _State_History/ for all holons")
    si.set_defaults(func=cmd_state_init)

    # ── kb-ensure-all ───────────────────────────────────────────
    ke = sub.add_parser("kb-ensure-all", help="Ensure every holon has a _kb.yaml")
    ke.set_defaults(func=cmd_kb_ensure_all)

    # ── attractor: unified attractor-field A(H) operations (Doc 20) ──
    af = sub.add_parser("attractor", help="Attractor-field A(H) operations (Doc 20)")
    afsub = af.add_subparsers(dest="subcmd", required=True)
    af_show = afsub.add_parser("show", help="Display A(H) for a holon")
    af_show.add_argument("holon_id")
    af_show.add_argument("--recompute", action="store_true", help="Recompute instead of reading cached")
    af_show.set_defaults(func=cmd_attractor)
    af_comp = afsub.add_parser("compute", help="Recompute A(H) from metabolic state and write to _meta.yaml")
    af_comp.add_argument("holon_id")
    af_comp.set_defaults(func=cmd_attractor)
    af_cmp = afsub.add_parser("compare", help="Resonance R(H1, H2) between two holons")
    af_cmp.add_argument("holon_id_1")
    af_cmp.add_argument("holon_id_2")
    af_cmp.set_defaults(func=cmd_attractor)
    af_basin = afsub.add_parser("basin", help="Show basin topology (STO/STS/noble)")
    af_basin.add_argument("holon_id")
    af_basin.set_defaults(func=cmd_attractor)
    af_list = afsub.add_parser("list", help="List holons in a given type-basin")
    af_list.add_argument("--type", required=True, help="type_class filter (e.g. sharer-sto)")
    af_list.set_defaults(func=cmd_attractor)

    # ── archetype: 8-role archetypal anatomy (Doc 08, Doc 20 §5) ──
    ar = sub.add_parser("archetype", help="Archetypal anatomy operations (Doc 08, Doc 20)")
    arsub = ar.add_subparsers(dest="subcmd", required=True)
    ar_show = arsub.add_parser("show", help="Display the 8-role load vector")
    ar_show.add_argument("holon_id")
    ar_show.set_defaults(func=cmd_archetype)
    ar_loop = arsub.add_parser("loop", help="Show Loop A or Loop B status")
    ar_loop.add_argument("holon_id")
    ar_loop.add_argument("--loop", required=True, choices=["A", "B"], help="A=Lesser, B=Greater")
    ar_loop.set_defaults(func=cmd_archetype)
    ar_bal = arsub.add_parser("balance", help="Show drive-balance on the 2-torus")
    ar_bal.add_argument("holon_id")
    ar_bal.set_defaults(func=cmd_archetype)
    ar_named = arsub.add_parser("named", help="List the 22 named archetypes (filter by --role or --complex)")
    ar_named.add_argument("--role", help="Filter by functional role (M/P/C/E/S/T/G/Ch)")
    ar_named.add_argument("--complex", help="Filter by complex (Mind/Body/Spirit/Choice)")
    ar_named.set_defaults(func=cmd_archetype)
    ar_coup = arsub.add_parser("coupling", help="Show Loop A → Loop B coupling state")
    ar_coup.add_argument("holon_id")
    ar_coup.set_defaults(func=cmd_archetype)

    # Added local subcommands
    ar_create = arsub.add_parser("create", help="Create all 8 archetype files for a holon")
    ar_create.add_argument("holon_id", help="Holon ID")
    ar_create.set_defaults(func=cmd_archetype)

    ar_list = arsub.add_parser("list", help="List archetype files for a holon")
    ar_list.add_argument("holon_id", help="Holon ID")
    ar_list.set_defaults(func=cmd_archetype)

    ar_read = arsub.add_parser("read", help="Read a specific archetype file content")
    ar_read.add_argument("holon_id", help="Holon ID")
    ar_read.add_argument("role", choices=["matrix", "potentiator", "catalyst", "experience", "significator", "transformation", "great_way", "choice"], help="Archetype role name")
    ar_read.set_defaults(func=cmd_archetype)

    # ── health: G_z/P_z trusted-anchor metrics (Phase 1, Doc 06/07 §6) ──
    ht = sub.add_parser("health", help="Compute G_z/P_z health metrics (Doc 06/07 §6)")
    ht.add_argument("holon_id")
    ht.add_argument("--compute", action="store_true", help="Compute and write to _meta.yaml (with provenance)")
    ht.set_defaults(func=cmd_health)

    # ── context: single-call context aggregation (Phase 2) ──
    ctx = sub.add_parser("context", help="Fetch a ContextPack — single-call intra/inter/extra context for AI agents")
    ctx.add_argument("holon_id")
    ctx.add_argument("--scope", default="intra+inter+extra",
                     help="intra | inter | extra | intra+inter | intra+inter+extra | analogues")
    ctx.add_argument("--depth", type=int, default=2,
                     help="0=identity, 1=+intra, 2=+inter+extra, 3=+analogues+provenance, 4=+evidence")
    ctx.add_argument("--no-analogues", action="store_true", help="Skip cross-domain analogue fetch")
    ctx.add_argument("--token-budget", type=int, default=4000, help="Token budget for prompt-block truncation")
    ctx.add_argument("--yaml", action="store_true", help="Output as YAML instead of prompt-block")
    ctx.set_defaults(func=cmd_context)

    # ── subgraph: typed hop-limited graph query (Phase 3) ──
    sg = sub.add_parser("subgraph", help="Extract a typed, hop-limited subgraph from the relationship graph")
    sg.add_argument("holon_id")
    sg.add_argument("--hops", type=int, default=2, help="Max BFS hops from start")
    sg.add_argument("--edge-type", help="Filter by edge type (parent|child|bridge|semantic|motif)")
    sg.add_argument("--bridge-type", help="Filter by bridge type (e.g. structural_isomorphism)")
    sg.add_argument("--scale", help="Filter by scale code (e.g. S11)")
    sg.add_argument("--type-class", help="Filter by attractor type_class")
    sg.add_argument("--resonance-above", type=float, help="Keep only nodes with R(start,node) > threshold")
    sg.add_argument("--same-basin", action="store_true", help="Keep only nodes in same STO/STS basin as start")
    sg.add_argument("--canonical-only", action="store_true", help="Drop ai-draft / canonical-hypothesis nodes")
    sg.add_argument("--format", default="text", choices=["text", "json", "toon"], help="Output format")
    sg.set_defaults(func=cmd_subgraph)

    # ── specialize: Doc 09e General Holonic Template (Phase 6) ──
    sp = sub.add_parser("specialize", help="Compute the 5-step specialization cycle (Doc 09e — central research question)")
    sp.add_argument("holon_id")
    sp.add_argument("--compute", action="store_true", help="Compute and write to _meta.yaml (with provenance)")
    sp.set_defaults(func=cmd_specialize)

    # ── shadow: standalone shadow config (Doc 08.5 §2) ──
    sh = sub.add_parser("shadow", help="Show dark/golden shadow config and A_M/A_P sign mapping")
    sh.add_argument("holon_id")
    sh.set_defaults(func=cmd_shadow)

    # ── ray: standalone ray-center (Doc 08.2) ──
    ry = sub.add_parser("ray", help="Show ray-center, crystallization, and transmutation phase")
    ry.add_argument("holon_id")
    ry.set_defaults(func=cmd_ray)

    # ── project: cross-axis predictive projection (discovery) ──
    pj = sub.add_parser("project", help="Project a holon's coordinate to a different octave/density/composition (predictive discovery)")
    pj.add_argument("holon_id")
    pj.add_argument("--to-octave", help="Project to a different octave (e.g. N-1, N+1)")
    pj.add_argument("--to-density", help="Project to a different density (1-7)")
    pj.add_argument("--to-sub-density", help="Project to a different sub-density (1-7)")
    pj.add_argument("--to-composition", help="Project to a different composition level (1-20, deprecated)")
    pj.add_argument("--to-collectivity", help="Project to a different collectivity (log10 of constituent count, e.g. 9=civilization)")
    pj.add_argument("--to-realm", help="Project to a different realm (Gross|Subtle|Causal)")
    pj.set_defaults(func=cmd_project)

    # ── holograph: holographic neighborhood exploration (PRIMARY RESEARCH TOOL) ──
    ex = sub.add_parser("holograph", help="Holographic neighborhood exploration (PRIMARY research tool — TOON output)")
    ex.add_argument("holon_id")
    ex.add_argument("--intra", type=int, default=1, help="Depth to explore BELOW (substrate, lower densities)")
    ex.add_argument("--extra", type=int, default=1, help="Depth to explore ABOVE (parent, Great Way, higher densities)")
    ex.add_argument("--density", default="auto", choices=["auto", "names", "headings", "full"], help="Output density")
    ex.add_argument("--include", help="Comma-separated items to include (attractor,health,archetype,shadow,ray,specialize,substrate,involution,choice,great_way)")
    ex.add_argument("--exclude", help="Comma-separated items to exclude")
    ex.add_argument("--token-budget", type=int, default=4000, help="Max tokens for output")
    # ── Universal-navigation output-modes (per 08.8.13) ──
    ex.add_argument("--law", action="store_true", help="OUTPUT MODE: show which Primal Distortion (Free Will/Love/Light) each substrate-layer carries (per 08.8.7)")
    ex.add_argument("--quantum", action="store_true", help="OUTPUT MODE: show quantum-phenomenon-to-Law mappings at D1 (per 08.8.8)")
    ex.add_argument("--veil", action="store_true", help="OUTPUT MODE: show Veil status and what it gates (per 08.8.3 §3.3)")
    ex.set_defaults(func=cmd_explore)

    # ── lineage: universal cross-octave ancestry/descent (NEW per 08.8.13) ──
    ln = sub.add_parser("lineage", help="Universal cross-octave lineage — trace ancestry (N-infinity to N) and descent (N to N+infinity)")
    ln.add_argument("holon_id")
    ln.add_argument("--ancestry", type=int, default=4, help="Number of octaves to trace BACKWARD (N, N-1, ..., N-N). Default: 4")
    ln.add_argument("--descent", type=int, default=0, help="Number of octaves to trace FORWARD (N, N+1, ..., N+N). Default: 0")
    ln.add_argument("--law", action="store_true", help="Show which Law each octave established (Free Will/Love/Light)")
    ln.add_argument("--weight", action="store_true", help="Show the 'weight' each prior octave contributes to this holon's source-field")
    ln.add_argument("--big-bang", action="store_true", help="Show the Big Bang as the N-1 to N transition (per 08.8.12)")
    ln.add_argument("--witness", action="store_true", help="Cross-reference with the Cosmology witness (per 08.8.10)")
    ln.set_defaults(func=cmd_lineage)

    # ── lens: the universal R&D lens command (NEW per 08.8.27) ──
    ls = sub.add_parser("lens", help="The universal R&D lens — map and place everything in the V/C/R/N coordinate map of reality")
    ls.add_argument("holon_id")
    ls.add_argument("--coordinate-map", action="store_true", help="Show the full V × C × R × N coordinate map (default)")
    ls.add_argument("--archetypes", action="store_true", help="Show the 8 archetypal roles' state at this coordinate")
    ls.add_argument("--axis", choices=["V", "C", "R", "N", "v", "c", "r", "n"], help="Show a specific axis profile (Verticality, Collectivity, Realm-Placement, or Nesting)")
    ls.set_defaults(func=cmd_lens)

    # ── docs: the ontology-as-tool (NEW per 08.8.28) ──
    dc = sub.add_parser("docs", help="Ontology doc navigation + semantic ingestion — the ontology-as-tool for AI agents")
    dc.add_argument("--list", action="store_true", help="List all ontology docs")
    dc.add_argument("--lens", action="store_true", help="Show the Framework Lens (the 8 Level-1 docs + NOT-our-framework list)")
    dc.add_argument("--headings", metavar="DOC_ID", help="Extract H1/H2/H3 headings from a specific doc")
    dc.add_argument("--read", metavar="DOC_ID", help="Read the full doc (prompt-injection ready)")
    dc.add_argument("--resolution", choices=["H1", "H1H2", "H1H2H3", "summary", "lens"], help="Ingest the ontology at a specific resolution")
    dc.set_defaults(func=cmd_docs)

    # ── theory: the full _THEORY/ navigation (NEW per 08.8.29) ──
    th = sub.add_parser("theory", help="Full _THEORY/ directory navigation — epistemology, ontology, witnesses, applications, instrumentation")
    th.add_argument("--list", action="store_true", help="List all _THEORY/ subdirectories and their docs")
    th.add_argument("--read", metavar="PATH", help="Read any _THEORY/ file by relative path (e.g., 01_Epistemology/5_Active_Refactor_Methodology.md)")
    th.add_argument("--headings", metavar="PATH", help="Extract H1/H2/H3 from any _THEORY/ file")
    th.add_argument("--epistemology", action="store_true", help="Navigate the 01_Epistemology/ directory")
    th.add_argument("--ontology", action="store_true", help="Navigate the 02_Ontology/ directory (same as holos docs)")
    th.add_argument("--witnesses", action="store_true", help="Navigate the 03_Witnesses/ directory")
    th.add_argument("--applications", action="store_true", help="Navigate the 04_Applications/ directory")
    th.add_argument("--instrumentation", action="store_true", help="Navigate the 05_Instrumentation/ directory")
    th.set_defaults(func=cmd_theory)

    # ── aggregate: CLI parity with MCP ──
    ag = sub.add_parser("aggregate", help="Aggregate holons by type-class, scale, or stage")
    ag.add_argument("--type-class", help="Filter by attractor type_class")
    ag.add_argument("--scale", help="Filter by scale code")
    ag.add_argument("--stage", help="Filter by developmental stage")
    ag.set_defaults(func=cmd_aggregate)

    # ── parents: CLI parity with MCP ──
    pa = sub.add_parser("parents", help="Get the ancestor chain for a holon")
    pa.add_argument("holon_id")
    pa.add_argument("--depth", type=int, default=5, help="Max depth to traverse")
    pa.set_defaults(func=cmd_parents)

    # ── children: CLI parity with MCP ──
    ch = sub.add_parser("children", help="Get children of a holon")
    ch.add_argument("holon_id")
    ch.add_argument("--depth", type=int, default=1, help="Depth of descendant traversal")
    ch.set_defaults(func=cmd_children)

    # ── comp-lens (comprehensive lens from local) ──────────────────────
    cle = sub.add_parser("comp-lens", help="Complete holonic analysis (the comprehensive local lens)")
    cle.add_argument("holon_id", help="Holon ID")
    cle.add_argument("--json", action="store_true")
    cle.set_defaults(func=cmd_comp_lens)

    # ── introspect ──────────────────────────────────────────────
    ip = sub.add_parser("introspect", help="Show complete archetype state for a holon")
    ip.add_argument("holon_id", help="Holon ID")
    ip.add_argument("--json", action="store_true")
    ip.set_defaults(func=cmd_introspect)

    # ── flow ────────────────────────────────────────────────────
    fl = sub.add_parser("flow", help="Trace currency flows through the holon")
    fl.add_argument("holon_id", help="Holon ID")
    fl.add_argument("--json", action="store_true")
    fl.set_defaults(func=cmd_flow)

    # ── topography ──────────────────────────────────────────────
    tp = sub.add_parser("topography", help="Show topographic position (actualized/potentiated ratio)")
    tp.add_argument("holon_id", help="Holon ID")
    tp.add_argument("--json", action="store_true")
    tp.set_defaults(func=cmd_topography)

    # ── harmonize ───────────────────────────────────────────────
    hz = sub.add_parser("harmonize", help="Check drive balance and shadow conditions")
    hz.add_argument("holon_id", help="Holon ID")
    hz.add_argument("--json", action="store_true")
    hz.set_defaults(func=cmd_harmonize)

    # ── shadows ──────────────────────────────────────────────────
    shs = sub.add_parser("shadows", help="Analyze shadow conditions across all archetypes")
    shs.add_argument("holon_id", help="Holon ID")
    shs.add_argument("--json", action="store_true")
    shs.set_defaults(func=cmd_shadows)

    # ── evolution ───────────────────────────────────────────────
    ev = sub.add_parser("evolution", help="Show evolutionary trajectory (Pz, direction)")
    ev.add_argument("holon_id", help="Holon ID")
    ev.add_argument("--json", action="store_true")
    ev.set_defaults(func=cmd_evolution)

    # ── octave ──────────────────────────────────────────────────
    oc = sub.add_parser("octave", help="Show dimensional position in the 7^n x 4 tree")
    oc.add_argument("holon_id", help="Holon ID")
    oc.add_argument("--json", action="store_true")
    oc.set_defaults(func=cmd_octave)

    # ── compare ─────────────────────────────────────────────────
    cp = sub.add_parser("compare", help="Compare two holons by archetype states and drives")
    cp.add_argument("id1", help="First holon ID")
    cp.add_argument("id2", help="Second holon ID")
    cp.add_argument("--json", action="store_true")
    cp.set_defaults(func=cmd_compare)

    # ── domain-synth ────────────────────────────────────────────
    ds = sub.add_parser("domain-synth", help="Synthesize metrics across holons in a directory")
    ds.add_argument("path", help="Directory path containing holons")
    ds.add_argument("--json", action="store_true")
    ds.set_defaults(func=cmd_domain_synth)

    # ── risk ────────────────────────────────────────────────────
    rk = sub.add_parser("risk", help="Topological risk analysis (OCI, BVI, Kirchhoff, SRI)")
    rk.add_argument("holon_id", help="Holon ID")
    rk.add_argument("--json", action="store_true")
    rk.set_defaults(func=cmd_risk)

    # ── iid ─────────────────────────────────────────────────────
    iid = sub.add_parser("iid", help="IID dimension scaling profile")
    iid.add_argument("ray_or_level", help="Ray name (red, yellow) or level code (UL06, 14)")
    iid.add_argument("--json", action="store_true")
    iid.set_defaults(func=cmd_iid)

    # ── spectrum ────────────────────────────────────────────────
    spt = sub.add_parser("spectrum", help="Spectral analysis (Laplacian eigenvalues, Fiedler vector)")
    spt.add_argument("holon_id", help="Holon ID")
    spt.add_argument("--json", action="store_true")
    spt.set_defaults(func=cmd_spectrum)

    # ── simulate ────────────────────────────────────────────────
    sm = sub.add_parser("simulate", help="Forward simulation (replicator dynamics)")
    sm.add_argument("holon_id", help="Holon ID")
    sm.add_argument("--steps", type=int, default=20, help="Number of simulation steps")
    sm.add_argument("--json", action="store_true")
    sm.set_defaults(func=cmd_simulate)

    # ── batch-lens ──────────────────────────────────────────────
    bl = sub.add_parser("batch-lens", help="Apply archetype lens across multiple holons")
    bl.add_argument("query", help="Query string to match holons (holon_id, name, slug, or path)")
    bl.add_argument("--json", action="store_true")
    bl.set_defaults(func=cmd_batch_lens)

    args = p.parse_args()
    # Propagate global flags to args namespace for subcommands
    if not hasattr(args, "json"): args.json = False
    if not hasattr(args, "dry_run"): args.dry_run = False
    sys.exit(args.func(args) or 0)


if __name__ == "__main__":
    main()
