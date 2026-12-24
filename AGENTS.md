# AGENTS.md

Replication of Brouty & Garcin, *A statistical test of market efficiency based on information
theory* (arXiv:2208.11976v1, 2022): the market-information estimator, its asymptotic gamma law, the
error bound of Theorem 2 and the efficiency test on 2021 daily data.

## Layout

- `src/config.py` — all experiment parameters.
- `src/estimator.py` — prefix counts and the estimator of Sec. 3.1.
- `src/asymptotics.py` — gamma law, p-values, Kolmogorov-Smirnov quantities.
- `src/error_bound.py` — Eq. 10.
- `src/market_test.py` — increase indicators and the rolling test of Secs. 3.3 and 4.
- `src/evaluation.py`, `src/plotting.py` — verdicts, tables and figures.
- `exp/` — `exp1_distribution`, `exp2_ks`, `exp3_bound`, `exp4_market`.
- `data/data_loader.py` — market data; `data/generate_synthetic.py` — simulated indicators.
- `tests/` — pytest; `results/` — aggregate tables, figures, `RESULTS.md`.

## Commands

```bash
pip install -r requirements.txt
python -m pytest
python -m pytest -m "not market_data"
python -m exp.exp1_distribution
python -m exp.exp2_ks
python -m exp.exp3_bound
python -m exp.exp4_market
```

The experiment commands run the full paper configuration. `./reproduce.sh` runs tests and
experiments.

## Conventions

- Parameters live only in `src/config.py`, each with meaning, unit and source.
- Data comes only through `data/`; the loader calls the QuantX Dataloader REST API.
- API keys (`DATALOADER_API_KEY`, `MASSIVE_API_KEY`) only in an uncommitted `.env`.
- Never commit market data or series derived from it; `results/` holds aggregate tables and static
  images.
- Unit tests use synthetic inputs. Market-data tests are marked `market_data`, use a reduced slice
  loaded once per session (`tests/conftest.py`) and are skipped without keys.
- Rerunning an experiment overwrites its files in `results/`; the numbers and verdicts in
  `results/RESULTS.md` must then be checked against them and updated by hand.
