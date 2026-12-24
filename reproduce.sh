#!/usr/bin/env bash
# Run the tests and every experiment; the Sec. 4 data needs the API keys of .env.example.
set -euo pipefail
cd "$(dirname "$0")"
python -m pytest
python -m exp.exp1_distribution
python -m exp.exp2_ks
python -m exp.exp3_bound
python -m exp.exp4_market
