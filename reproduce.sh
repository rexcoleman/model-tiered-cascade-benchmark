#!/usr/bin/env bash
# reproduce.sh — Reproduce all experiments for model-tiered cascade benchmark.
# Requires: ANTHROPIC_API_KEY set, python3, multi-agent-security repo at ~/multi-agent-security
#
# Cost: ~$15-25 for real agent experiments (Claude Haiku + Sonnet API calls)
# Time: ~15-30 minutes (API latency-bound)
# Compute: 2 CPU, 8GB RAM (no GPU)

set -euo pipefail

echo "=== Model-Tiered Agent Cascade Benchmark — Reproduction ==="
echo "Date: $(date -Iseconds)"
echo ""

# Check prerequisites
if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
    echo "ERROR: ANTHROPIC_API_KEY not set"
    echo "Graceful degradation: running simulation-only experiments"
    SIM_ONLY=true
else
    SIM_ONLY=false
fi

if [ ! -d "$HOME/multi-agent-security/src" ]; then
    echo "ERROR: multi-agent-security repo not found at ~/multi-agent-security"
    exit 1
fi

# Run tests first
echo "--- Running tests ---"
python3 -m pytest tests/ -v || { echo "FAIL: Tests must pass before experiments"; exit 1; }

# Run simulation experiments (no API key needed)
echo ""
echo "--- Running simulation experiments ---"
python3 src/run_experiments.py --mode simulation

# Run real agent experiments (needs API key)
if [ "$SIM_ONLY" = false ]; then
    echo ""
    echo "--- Running real agent experiments ---"
    python3 src/run_experiments.py --mode real_agents
fi

echo ""
echo "--- Generating figures ---"
python3 src/make_figures.py

echo ""
echo "=== Reproduction complete ==="
echo "Results: outputs/experiments/"
echo "Figures: blog/images/"
