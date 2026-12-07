#!/bin/sh
# Register the pcsx2-agent MCP server (the general debugging fork's bridge) for this
# repository and the sibling port, local scope. Every path is derived from where this
# file is, so run it again after the repositories move: a local-scope registration is
# keyed by the project's absolute path and holds absolute paths.
#
#   tools/register_pcsx2_agent_mcp.sh            # both repositories
#   PCSX2_AGENT_REPO=/path/to/pcsx2-agent tools/register_pcsx2_agent_mcp.sh
#
# The settings are the ones tools/pcsx2_session.py uses (docs/PCSX2_FORK.md "Settings").
set -eu
DECOMP=$(cd "$(dirname "$0")/.." && pwd)
PORT=$(cd "$DECOMP/../extermination-recomp" 2>/dev/null && pwd || true)
FORK=${PCSX2_AGENT_REPO:-$HOME/Developer/pcsx2-agent}
BRIDGE=$FORK/agent/mcp-server/pcsx2_agent_mcp.py
PY=${PCSX2_AGENT_PYTHON:-$(command -v python3)}
KEEP=${PCSX2_AGENT_KEEP:-$HOME/Library/Application Support/pcsx2-agent/extermination/keep}
[ -f "$BRIDGE" ] || { echo "no bridge at $BRIDGE (set PCSX2_AGENT_REPO)" >&2; exit 1; }
for repo in "$DECOMP" "$PORT"; do
    [ -n "$repo" ] && [ -d "$repo" ] || continue
    (
        cd "$repo"
        claude mcp remove pcsx2-agent -s local >/dev/null 2>&1 || true
        claude mcp add pcsx2-agent -s local \
            -e "PCSX2_AGENT_BIOS_DIR=$DECOMP/build/startup-reference/portable-data/bios" \
            -e "PCSX2_AGENT_INI=$DECOMP/build/startup-reference/inis/PCSX2.ini" \
            -e "PCSX2_AGENT_ISO=$DECOMP/Extermination-rebuilt.iso" \
            -e "PCSX2_AGENT_PROFILE=$DECOMP/config/pcsx2-agent-profile.json" \
            -e "PCSX2_AGENT_LOCK=$DECOMP/build/.pcsx2.lock" \
            -e "PCSX2_AGENT_KEEP=$KEEP" \
            -- "$PY" "$BRIDGE"
        echo "registered in $repo"
    )
done
