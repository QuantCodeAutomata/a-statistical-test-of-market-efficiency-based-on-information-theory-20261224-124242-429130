# Results

**A statistical test of market efficiency based on information theory**,
Xavier Brouty and Matthieu Garcin, 2022, [arXiv:2208.11976v1](https://arxiv.org/abs/2208.11976v1).

Paper values taken from figures are read from the plots and carry that precision.

Verdicts: **reproduced** — within 10% of the paper value (or within the reading precision of the
figure) and the qualitative statement holds; **not reproduced** — opposite sign, a difference above
50%, or a qualitative statement that fails; **partially reproduced** — otherwise.

All experiments were run in the paper's configuration.

## Monte Carlo validation of the asymptotic gamma distribution of the market information estimator under the EMH

Sec. 3.2.2, Figs. 2-3.

Setup: 1,000 trajectories of i.i.d. Bernoulli(1/2) indicators for (L, n) = (1, 100) and (2, 4000);
the simulated estimates are compared with Gamma(2^(L-1), 1/(n ln 2)).

Simulated against asymptotic distribution (`exp1_summary.csv`):

| L, n | mean (sim. / gamma) | std (sim. / gamma) | 95% quantile (sim. / gamma) | largest CDF gap |
|---|---|---|---|---|
| 1, 100 | 0.01427 / 0.01443 | 0.01319 / 0.01443 | 0.0409 / 0.0432 | 0.048 |
| 2, 4000 | 0.000749 / 0.000721 | 0.000519 / 0.000510 | 0.00178 / 0.00171 | 0.031 |

Levels read from the figures (`exp1_levels.csv`):

| L, n | information | quantity | this replication | paper | verdict |
|---|---|---|---|---|---|
| 1, 100 | 0 | asymptotic PDF | 69.31 | 69 | reproduced |
| 1, 100 | 0.01 | asymptotic PDF | 34.66 | 35 | reproduced |
| 1, 100 | 0.06 | asymptotic PDF | 1.08 | 1 | reproduced |
| 1, 100 | 0 | simulated CDF | 0.000 | 0 | reproduced |
| 1, 100 | 0.01 | simulated CDF | 0.499 | 0.50 | reproduced |
| 1, 100 | 0.07 | simulated CDF | 0.998 | 1 | reproduced |
| 2, 4000 | 0.00036 | asymptotic PDF | 1019.98 | 1020 | reproduced |
| 2, 4000 | 0.0005 | simulated CDF | 0.383 | 0.40 | reproduced |
| 2, 4000 | 0.0025 | simulated CDF | 0.993 | 0.99 | reproduced |

The statement that the simulated and asymptotic distributions almost coincide is **reproduced**
(`exp1_distribution_L1_n100.png`, `exp1_distribution_L2_n4000.png`).

## Kolmogorov-Smirnov assessment of the validity of the gamma approximation as a function of the sample size n

Sec. 3.2.2, Fig. 4.

Setup: for each n, 1,000 trajectories with L = 1 and the two-sided Kolmogorov-Smirnov distance to
Gamma(1, 1/(n ln 2)). The first column of statistics is one seeded set of trajectories, as in the
paper. The median and central 95% range come from 200 further independent sets and measure the
Monte Carlo dispersion (`exp2_ks.csv`).

| n | one set | paper | median of 200 sets | 95% range of 200 sets | verdict (one set) |
|---|---|---|---|---|---|
| 20 | 0.113 | 0.099 | 0.112 | 0.091 – 0.144 | partially reproduced |
| 40 | 0.059 | 0.085 | 0.067 | 0.054 – 0.095 | partially reproduced |
| 60 | 0.051 | 0.070 | 0.052 | 0.040 – 0.071 | partially reproduced |
| 80 | 0.035 | 0.054 | 0.047 | 0.034 – 0.070 | partially reproduced |
| 100 | 0.035 | 0.042 | 0.042 | 0.030 – 0.062 | partially reproduced |
| 150 | 0.026 | 0.035 | 0.037 | 0.025 – 0.054 | partially reproduced |
| 200 | 0.027 | 0.030 | 0.034 | 0.023 – 0.057 | partially reproduced |
| 300 | 0.057 | 0.026 | 0.030 | 0.019 – 0.053 | not reproduced |
| 400 | 0.045 | 0.025 | 0.031 | 0.019 – 0.050 | not reproduced |
| 600 | 0.028 | 0.027 | 0.028 | 0.017 – 0.050 | reproduced |
| 800 | 0.031 | 0.027 | 0.027 | 0.016 – 0.052 | partially reproduced |
| 1000 | 0.021 | 0.025 | 0.026 | 0.016 – 0.056 | partially reproduced |

All twelve paper values lie inside the 95% range of the 200 sets.

Critical lines for 1,000 trajectories (`exp2_critical.csv`):

| p-value | exact Kolmogorov critical value | line in Fig. 4 | verdict | p-value of the Fig. 4 line |
|---|---|---|---|---|
| 5% | 0.0428 | 0.0384 | partially reproduced | 10.2% |
| 1% | 0.0513 | 0.0433 | partially reproduced | 4.6% |
| 0.1% | 0.0615 | 0.0492 | partially reproduced | 1.5% |

Conclusion "the asymptotic distribution is valid for n ≳ 100", taken as the smallest n of the grid
from which the statistic stays below the 5% critical value:

| statistics | with exact critical value | with the Fig. 4 line | verdict |
|---|---|---|---|
| one set | 600 | 600 | not reproduced |
| median of 200 sets | 100 | — | reproduced |
| values read from Fig. 4 | — | 150 | — |

The decrease of the statistic with n at small n, followed by a flat level set by the 1,000
trajectories, is **reproduced** (`exp2_ks.png`).

## Numerical evaluation of the asymptotic error bound of the characteristic-function approximation (Theorem 2) as a function of q and n_j

Sec. 3.2.1, Fig. 1.

Setup: Eq. 10 with ε = 1, p = 1/2, t = 1 and the paper's Lah numbers
L(k, l) = C(k−1, l−1) k!/l!, which give 24, 36, 12, 1 for k = 4 (`exp3_bounds.csv`).

Each cell is *computed / read from Fig. 1*; a dash marks a curve hidden by the horizontal axis.
Readings carry the width of the plotted lines (±0.0035), which matters for the small values: q = 2
at n_j = 400 and q = 3 at n_j = 1000 agree only within this precision.

| q | n_j = 200 | 400 | 600 | 800 | 1000 | verdict |
|---|---|---|---|---|---|---|
| 2 | 0.0137 / 0.013 | 0.0041 / 0.006 | 0.0020 / — | 0.0012 / — | 0.0008 / — | reproduced |
| 3 | 0.0757 / 0.076 | 0.0212 / 0.020 | 0.0101 / 0.011 | 0.0060 / 0.007 | 0.0040 / 0.006 | reproduced |
| 4 | 0.2699 / 0.271 | 0.0736 / 0.073 | 0.0344 / 0.034 | 0.0201 / 0.020 | 0.0132 / 0.013 | reproduced |
| 5 | 0.7306 / 0.734 | 0.1958 / 0.196 | 0.0906 / 0.090 | 0.0525 / 0.052 | 0.0343 / 0.034 | reproduced |

Claims of Sec. 3.2.1 (`exp3_rates.csv`, `exp3_bounds.png`):

- The bound for q = 2 is O(n_j^(-1.75)): fitted exponent −1.75, **reproduced**.
- "The lower q, the lower the bound, regardless of n_j", over the plotted range up to n_j = 1000:
  **reproduced**.
- The same statement for every n_j: **not reproduced**. The exponent −2 + 1/(2q) of Eq. 10 is
  more negative for larger q, so the curve for q = 3 falls below the one for q = 2 beyond
  n_j ≈ 1.6 × 10^11 (q = 4 beyond 4.4 × 10^12, q = 5 beyond 6.4 × 10^13).

## Empirical statistical test of market efficiency on CAC 40, Russell 2000, Perficient stock, and BTC/USD in 2021

Sec. 4, Fig. 6.

Setup: daily closes from 1 January to 31 December 2021, increase indicators, rolling window of
n = 100 returns, L = 1, and p-values from Gamma(1, 1/(100 ln 2)).

| asset | symbol | source | price days | estimation dates | first estimate (paper) |
|---|---|---|---|---|---|
| CAC 40 | ^FCHI | Yahoo Finance | 258 | 158 | 26 May (26 May) |
| Russell 2000 | ^RUT | Yahoo Finance | 252 | 152 | 27 May (27 May) |
| Perficient | PRFT | Massive | 252 | 152 | 27 May (27 May) |
| BTC/USD | X:BTCUSD | Massive | 365 | 265 | 11 April (11 April) |

Share of dates on which market efficiency is rejected, in % (`exp4_rejections.csv`):

| asset | confidence | this replication | paper | verdict |
|---|---|---|---|---|
| CAC 40 | 95% | 60.1 | 60.8 | reproduced |
| CAC 40 | 99% | 32.3 | 31.0 | reproduced |
| CAC 40 | 99.9% | 4.4 | 4.4 | reproduced |
| Russell 2000 | 95% | 0.0 | 0 (never) | reproduced |
| Russell 2000 | 99% | 0.0 | 0 (never) | reproduced |
| Russell 2000 | 99.9% | 0.0 | 0 (never) | reproduced |
| Perficient | 95% | 55.9 | 57.0 | reproduced |
| Perficient | 99% | 14.5 | 15.2 | reproduced |
| BTC/USD | 95% | 1.9 | 4.2 | not reproduced |

With Yahoo Finance quotes for BTC/USD and the same code, the 95% share is 4.15%, which
**reproduces** the paper value (`exp4_summary.csv`, row "BTC/USD (Yahoo quotes)").

Threshold lines of Fig. 6 (`exp4_thresholds.csv`):

| confidence | threshold (bits) | paper | verdict |
|---|---|---|---|
| 95% | 0.0432 | 0.0432 | reproduced |
| 99% | 0.0664 | 0.0664 | reproduced |
| 99.9% | 0.0997 | 0.0997 | reproduced |

Qualitative statements of Sec. 4:

- Mean market information is lower for Russell 2000 (0.0078) and BTC/USD (0.0149) than for CAC 40
  (0.0532) and Perficient (0.0473): **reproduced** (`exp4_summary.csv`).
- CAC 40 carries more information than Perficient in June (mean 0.083 against 0.044) and less in
  late October (0.042 against 0.065): **reproduced** (`exp4_ranking.csv`).
- Market information varies over time: **reproduced** (`exp4_information.png`).

## Deviations from the paper

Data

- The paper does not specify its data provider or price field. Daily dividend-adjusted bars are
  loaded through the QuantX Dataloader: Perficient and BTC/USD from Massive, the CAC 40 and
  Russell 2000 indices from Yahoo Finance, because Massive has no CAC 40 series and the Russell 2000
  index is outside the Massive entitlement used.
- BTC/USD: the gap in the 95% rejection share (1.9% against 4.2%) comes from the quote provider, as
  the Yahoo Finance series gives 4.15% with the same code. The headline figure keeps the Massive
  series.
- The paper's "one year of daily data" is taken as calendar year 2021 with no earlier prices: the
  first estimates then fall on the first dates of Fig. 6.

Settings fixed by the paper's figures and formulas

- Kolmogorov-Smirnov grid: that of Fig. 4, n = 20, 40, 60, 80, 100, 150, 200, 300, 400, 600, 800
  and 1000. It includes n = 100 and has no point at n = 10.
- For L = 2 the asymptotic density is a gamma law of shape 2: it is zero at 0 and peaks at
  1/(n ln 2) = 0.00036, at about 1020 (Fig. 3). The comparison is made at this peak, not at 0.
- Lah numbers follow the formula of Theorem 2, L(4, l) = 24, 36, 12, 1.

Choices the paper leaves open

- Sec. 3.2.2 writes p_j^L = n_j/n, but a window of n indicators holds only n − L pairs of a prefix
  and the following value. The counts are divided by n − L, so that the prefix probabilities sum
  to one. Dividing by n gives 31.0% instead of 32.3% for CAC 40 at 99% (paper: 31.0%) and 13.2%
  instead of 14.5% for Perficient at 99% (paper: 15.2%); the other shares are unchanged. Windows
  of n pairs are a further variant (`exp4_sensitivity.csv`). In the Kolmogorov-Smirnov
  experiment, dividing by n moves the median at n = 20 from 0.112 to 0.097 (Fig. 4: 0.099) but
  moves those at n = 40, 60 and 80 further from Fig. 4 (`exp2_ks.csv`, column
  `replication_median_p_over_n`).
- Random seed 20221125. The 200 additional sets of trajectories in the Kolmogorov-Smirnov
  experiment are an addition to the paper.
- Histogram bin widths of the simulated densities are 0.0005 (L = 1) and 0.00002 (L = 2).
- "Late October" is taken as 15–31 October.

Differences from the reported results

- Kolmogorov-Smirnov statistics at n = 300 and 400, and therefore the threshold n from which one
  set stays below the critical value, differ because of Monte Carlo sampling: the median of 200
  sets gives 0.030 and 0.031 and a threshold of 100.
- At n = 40, 60 and 80 the values of Fig. 4 are above the median of the 200 sets, although inside
  their 95% range. No cause beyond sampling variability was identified.
- The critical lines of Fig. 4 are lower than the exact Kolmogorov critical values for 1,000
  observations at the p-values the paper gives for them. The paper does not say how they were
  computed.

## Not reproduced

- Figure 5 (information level matching p-values of 5%, 1% and 0.1% for various n) is not drawn: it
  tabulates the gamma quantiles, which are computed here only at the n = 100 used by the test of
  Sec. 4 (`exp4_thresholds.csv`).
