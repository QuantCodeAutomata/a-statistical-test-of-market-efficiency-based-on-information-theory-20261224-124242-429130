# A statistical test of market efficiency based on information theory

Replication of Xavier Brouty and Matthieu Garcin, *A statistical test of market efficiency based on
information theory*, 2022, [arXiv:2208.11976v1](https://arxiv.org/abs/2208.11976v1).

The paper measures market information as the difference between the entropy of price-increase
sequences in an efficient market and their observed entropy,
`I^(L+1) = H*^(L+1) − H^(L+1)`, and shows that under market efficiency its estimator follows
asymptotically a Gamma(2^(L−1), 1/(n ln 2)) law. This gives a statistical test of market
efficiency.

## Experiments

| script | content | paper |
|---|---|---|
| `exp.exp1_distribution` | simulated estimator against the asymptotic gamma law | Sec. 3.2.2, Figs. 2-3 |
| `exp.exp2_ks` | Kolmogorov-Smirnov statistic against the sample size n | Sec. 3.2.2, Fig. 4 |
| `exp.exp3_bound` | error bound of Theorem 2 for several q | Sec. 3.2.1, Fig. 1 |
| `exp.exp4_market` | efficiency test on CAC 40, Russell 2000, Perficient and BTC/USD in 2021 | Sec. 4, Fig. 6 |

Findings, comparison with the paper and deviations are in [results/RESULTS.md](results/RESULTS.md).

## Setup

Tested with Python 3.12.

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in both API keys; only needed for the Sec. 4 data
```

## Run

From the repository root:

```bash
python -m exp.exp1_distribution
python -m exp.exp2_ks
python -m exp.exp3_bound
python -m exp.exp4_market
```

`./reproduce.sh` runs the tests and all four experiments. Each experiment uses the paper's full
configuration and finishes within minutes. Tables (`.csv`) and figures (`.png`) are written to
`results/`.

## Tests

```bash
python -m pytest                        # all tests
python -m pytest -m "not market_data"   # without the tests that need the API keys
```

## Data

Experiments 1-3 need no external data. Experiment 4 loads daily bars through the
[QuantX Dataloader](https://quantx.limex.pro/) REST API (`data/data_loader.py`): Perficient and
BTC/USD from [Massive](https://massive.com/), the two stock indices from Yahoo Finance.

## Layout

```
src/     estimator, asymptotic law, Theorem 2 bound, market test, evaluation, plots, parameters
exp/     one script per experiment
data/    market-data loader and generator of the efficient-market indicators
tests/   unit tests of src/ and tests of the experiment workflows
results/ aggregate tables, figures and RESULTS.md
```
