#!/usr/bin/env python3
"""Regenerate graphify outputs using the Python API."""

import json
import sys
from pathlib import Path

# Ensure graphify is importable (editable install)
sys.path.insert(0, str(Path.home() / "Documents/GitHub/graphify"))

import networkx as nx
import graphify

OUT = Path("graphify-out")
OUT.mkdir(exist_ok=True)

print("Loading graph.json...")
with open(OUT / "graph.json", "r") as f:
    data = json.load(f)

print(f"Loaded {len(data.get('nodes', []))} nodes, {len(data.get('links', []))} links, {len(data.get('hyperedges', []))} hyperedges")

# Rebuild NetworkX graph from node-link format
G = nx.DiGraph()
for n in data.get("nodes", []):
    nid = n.get("id") or n.get("norm_label", str(n))
    G.add_node(nid, **n)
for e in data.get("links", []):
    src = e.get("source") or e.get("from")
    dst = e.get("target") or e.get("to")
    if src is None or dst is None:
        continue
    G.add_edge(src, dst, **e)

print(f"Graph has {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# Run clustering
print("Running clustering...")
communities = graphify.cluster(G)
print(f"Found {len(communities)} communities")

# Community labels (just use IDs for now, or first node's label)
community_labels = {}
member_counts = {}
for cid, members in communities.items():
    community_labels[cid] = f"Community {cid}"
    member_counts[cid] = len(members)
    if members:
        first_node = G.nodes[members[0]]
        label = first_node.get("label") or first_node.get("norm_label", str(members[0]))
        community_labels[cid] = f"{label} ({len(members)})"

# Scoring
print("Scoring communities...")
cohesion_scores = {}
for cid, members in communities.items():
    try:
        cohesion_scores[cid] = graphify.cohesion_score(G, members)
    except Exception as ex:
        cohesion_scores[cid] = 0.0
        print(f"  Warning: cohesion failed for community {cid}: {ex}")

detection_result = {
    "warning": False,
    "total_files": len(data.get("nodes", [])),
    "total_words": sum(len(G.nodes[n].get("label", "").split()) for n in G.nodes()),
}

token_cost = {"input": 0, "output": 0}  # Can't calculate retroactively

# Analysis
print("Finding god nodes...")
god_node_list = graphify.god_nodes(G, top_n=10)
print(f"  {len(god_node_list)} god nodes")

print("Finding surprising connections...")
surprise_list = graphify.surprising_connections(G, communities, top_n=10)
print(f"  {len(surprise_list)} surprising connections")

print("Suggesting questions...")
try:
    suggested_questions = graphify.suggest_questions(G, communities, community_labels, top_n=10)
except Exception as ex:
    suggested_questions = []
    print(f"  Warning: suggest_questions failed: {ex}")

# Generate report
print("Generating GRAPH_REPORT.md...")
report = graphify.generate(
    G,
    communities,
    cohesion_scores,
    community_labels,
    god_node_list,
    surprise_list,
    detection_result,
    token_cost,
    root=str(OUT),
    suggested_questions=suggested_questions,
)
with open(OUT / "GRAPH_REPORT.md", "w") as f:
    f.write(report)
print(f"  Wrote {len(report)} chars")

# Export HTML
print("Generating graph.html...")
try:
    graphify.to_html(
        G,
        communities,
        output_path=str(OUT / "graph.html"),
        community_labels=community_labels,
        member_counts=member_counts,
    )
    print("  Done")
except Exception as ex:
    print(f"  Warning: to_html failed: {ex}")

# Export JSON
print("Generating graph.json (overwrite)...")
try:
    graphify.to_json(
        G,
        communities,
        output_path=str(OUT / "graph.json"),
        force=True,
    )
    print("  Done")
except Exception as ex:
    print(f"  Warning: to_json failed: {ex}")

print("Pipeline complete!")
