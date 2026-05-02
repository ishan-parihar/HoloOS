#!/bin/bash
# CivilizationOS — One-command bootstrap for collaborators
#
# Bootstraps everything a new collaborator needs:
#   1. Creates project-local Python venv
#   2. Installs mempalace (semantic document search)
#   3. Installs graphify (knowledge graph generation)
#   4. Installs Claude Code hooks (auto-save conversations to mempalace)
#   5. Initializes mempalace palace and mines initial documents
#
# Usage: ./setup.sh
#
# Environment variables:
#   MEMPALACE_VENV    — override venv path (default: $PROJECT_ROOT/.mempalace-venv)
#   MEMPALACE_SKIP_INIT — set to "1" to skip mempalace init (for re-runs)
#   GRAPHIFY_SOURCE   — graphify install source: "pip" (default), "git", or path to local clone
#   MEMPALACE_SOURCE  — mempalace install source: "git" (default), or "pip"

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "=== CivilizationOS Setup ==="
echo "Project root: $PROJECT_ROOT"

# --- 1. Create project-local Python venv ---
MEMPALACE_VENV="${MEMPALACE_VENV:-$PROJECT_ROOT/.mempalace-venv}"

if [ ! -d "$MEMPALACE_VENV" ]; then
    echo ""
    echo "[1/5] Creating Python venv at $MEMPALACE_VENV ..."
    python3 -m venv "$MEMPALACE_VENV"
    echo "      Done."
else
    echo ""
    echo "[1/5] Python venv already exists at $MEMPALACE_VENV (skipping)"
fi

PIP="$MEMPALACE_VENV/bin/pip"

# --- 2. Install mempalace ---
echo ""
echo "[2/5] Installing mempalace (semantic search)..."
MEMPALACE_SOURCE="${MEMPALACE_SOURCE:-git}"
case "$MEMPALACE_SOURCE" in
    git)
        echo "      Source: git+https://github.com/MemPalace/mempalace.git"
        echo "      (This downloads chromadb/numpy, may take a few minutes)..."
        $PIP install git+https://github.com/MemPalace/mempalace.git 2>&1
        ;;
    pip)
        echo "      Source: PyPI (mempalace)"
        $PIP install mempalace 2>&1
        ;;
    *)
        echo "      Source: $MEMPALACE_SOURCE (local)"
        $PIP install -e "$MEMPALACE_SOURCE" 2>&1
        ;;
esac
echo "      Done."

# --- 3. Install graphify ---
echo ""
echo "[3/5] Installing graphify (knowledge graph)..."
GRAPHIFY_SOURCE="${GRAPHIFY_SOURCE:-pip}"
case "$GRAPHIFY_SOURCE" in
    pip)
        echo "      Source: PyPI (graphifyy)"
        $PIP install graphifyy 2>&1
        ;;
    git)
        echo "      Source: git+https://github.com/safishamsi/graphify.git"
        $PIP install git+https://github.com/safishamsi/graphify.git 2>&1
        ;;
    *)
        echo "      Source: $GRAPHIFY_SOURCE (local)"
        if [ -d "$GRAPHIFY_SOURCE" ]; then
            $PIP install -e "$GRAPHIFY_SOURCE" 2>&1
        else
            echo "      WARNING: $GRAPHIFY_SOURCE not found. Skipping."
        fi
        ;;
esac
echo "      Done."

# --- 4. Install Claude Code hooks ---
echo ""
echo "[4/5] Installing Claude Code hooks..."
mkdir -p "$HOME/.claude/hooks"
cp "$PROJECT_ROOT/hooks/mempal_save_hook.sh" "$HOME/.claude/hooks/"
cp "$PROJECT_ROOT/hooks/mempal_precompact_hook.sh" "$HOME/.claude/hooks/"
chmod +x "$HOME/.claude/hooks/mempal_save_hook.sh" "$HOME/.claude/hooks/mempal_precompact_hook.sh"
echo "      Installed to $HOME/.claude/hooks/"

echo ""
echo "      Configuring .claude/settings.local.json..."
cat > "$HOME/.claude/settings.local.json" << SETTINGSEOF
{
  "hooks": {
    "Stop": [{
      "matcher": "*",
      "hooks": [{
        "type": "command",
        "command": "$HOME/.claude/hooks/mempal_save_hook.sh",
        "timeout": 30
      }]
    }],
    "PreCompact": [{
      "hooks": [{
        "type": "command",
        "command": "$HOME/.claude/hooks/mempal_precompact_hook.sh",
        "timeout": 30
      }]
    }]
  }
}
SETTINGSEOF
echo "      Written to $HOME/.claude/settings.local.json"

# --- 5. Initialize mempalace palace ---
echo ""
echo "[5/5] Initializing mempalace palace..."
if [ "${MEMPALACE_SKIP_INIT:-}" != "1" ]; then
    if [ ! -f "$PROJECT_ROOT/mempalace.yaml" ]; then
        "$MEMPALACE_VENV/bin/mempalace" init "$PROJECT_ROOT" --yes --auto-mine --no-llm
        echo "      Palace initialized and initial document mine complete."
    else
        echo "      mempalace.yaml already exists — running mine to update index..."
        "$MEMPALACE_VENV/bin/mempalace" mine "$PROJECT_ROOT" --mode projects 2>&1 | tail -2
        echo "      Mine complete."
    fi
else
    echo "      Skipped (MEMPALACE_SKIP_INIT=1)"
fi

echo ""
echo "=== Setup complete! ==="
echo ""
echo "What was installed:"
echo "  - mempalace v3.3.3  — semantic document search"
echo "  - graphify           — knowledge graph generation"
echo "  - Claude Code hooks  — auto-save conversations"
echo "  - mempalace palace   — indexed your documents"
echo ""
echo "Quick test commands:" && \
echo "  .mempalace-venv/bin/mempalace search --wing civilizationos --results 5 \"your topic\""
echo "  python3 -c \"import json, networkx as nx; g=nx.node_link_graph(json.load(open('graphify-out/graph.json'))); print(g.number_of_nodes(), 'nodes')\""
echo ""
echo "See: 99_KNOWLEDGE_BASE_INTEGRATION.md for full documentation"
