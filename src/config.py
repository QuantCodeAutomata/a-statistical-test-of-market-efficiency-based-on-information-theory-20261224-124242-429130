"""Experiment parameters of Brouty & Garcin, arXiv:2208.11976v1."""

from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"

# --- Common ------------------------------------------------------------------
# Seed of the Monte Carlo generator (integer); not specified in the paper.
SEED = 20221125

# --- Exp. 1: asymptotic gamma distribution (Sec. 3.2.2, Figs. 2-3) -----------
# (L, n) pairs: prefix length (symbols) and trajectory length (indicators), Figs. 2-3.
EXP1_CONFIGS = ((1, 100), (2, 4000))
# Number of simulated trajectories per pair (count), Sec. 3.2.2.
EXP1_N_PATHS = 1000
# Information values (bits) at which the PDF/CDF levels of Figs. 2-3 are compared, one tuple per pair.
EXP1_REFERENCE_X = ((0.0, 0.01, 0.06, 0.07), (0.00036, 0.0005, 0.0025))
# Asymptotic PDF levels read from Figs. 2-3 at those points (density; None: not readable).
EXP1_PAPER_PDF = ((69.0, 35.0, 1.0, None), (1020.0, None, None))
# CDF levels read from Figs. 2-3 at those points (probability; None: not readable).
EXP1_PAPER_CDF = ((0.0, 0.50, None, 1.0), (None, 0.40, 0.99))
# Histogram bin width of the simulated PDF, one per pair (bits); not specified in the paper.
EXP1_BIN_WIDTH = (0.0005, 0.00002)
# Right end of the horizontal axis, one per pair (bits), Figs. 2-3.
EXP1_X_MAX = (0.08, 0.004)
# Precision of the PDF readings of Figs. 2-3 (density).
EXP1_PDF_RESOLUTION = 1.0
# Precision of the CDF readings of Figs. 2-3 (probability).
EXP1_CDF_RESOLUTION = 0.01

# --- Exp. 2: Kolmogorov-Smirnov statistic against n (Sec. 3.2.2, Fig. 4) -----
# Prefix length (symbols), Fig. 4.
EXP2_LENGTH = 1
# Numbers of observations (indicators) plotted in Fig. 4.
EXP2_N_GRID = (20, 40, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000)
# KS statistics read from Fig. 4 at EXP2_N_GRID (dimensionless).
EXP2_PAPER_KS = (0.099, 0.085, 0.070, 0.054, 0.042, 0.035, 0.030, 0.026, 0.025, 0.027, 0.027, 0.025)
# Precision of the KS readings of Fig. 4: half a unit of the third decimal (KS units).
EXP2_READ_RESOLUTION = 0.0005
# Number of simulated trajectories per n (count), Sec. 3.2.2.
EXP2_N_PATHS = 1000
# p-values of the three critical lines (probabilities), Fig. 4.
EXP2_ALPHAS = (0.05, 0.01, 0.001)
# Heights of the three critical lines read from Fig. 4 (KS units), same order as EXP2_ALPHAS.
EXP2_PAPER_CRITICAL = (0.0384, 0.0433, 0.0492)
# Independent repetitions used to measure the Monte Carlo dispersion of the KS statistic (count);
# not part of the paper.
EXP2_N_REPLICATIONS = 200

# --- Exp. 3: error bound of Theorem 2 (Sec. 3.2.1, Fig. 1) -------------------
# Free parameter q of the Hoelder inequality (dimensionless), Fig. 1.
EXP3_Q_VALUES = (2, 3, 4, 5)
# Values of n_j (observations) at which the bound is tabulated, Fig. 1 axis ticks.
EXP3_N_VALUES = (200, 400, 600, 800, 1000)
# Smallest and largest n_j of the plotted curves (observations), Fig. 1.
EXP3_PLOT_RANGE = (10, 1000)
# Prefix probability p_j^L (probability), Fig. 1.
EXP3_P = 0.5
# Argument t of the characteristic function (dimensionless), Fig. 1.
EXP3_T = 1.0
# Heights of the curves read from Fig. 1, one row per q, at EXP3_N_VALUES
# (dimensionless; None: the curve is hidden by the horizontal axis).
EXP3_PAPER_BOUNDS = (
    (0.013, 0.006, None, None, None),
    (0.076, 0.020, 0.011, 0.007, 0.006),
    (0.271, 0.073, 0.034, 0.020, 0.013),
    (0.734, 0.196, 0.090, 0.052, 0.034),
)
# Resolution of the readings of Fig. 1: half the width of a plotted line (dimensionless).
EXP3_READ_RESOLUTION = 0.0035

# --- Exp. 4: test of market efficiency on 2021 data (Sec. 4, Fig. 6) ---------
# First and last calendar day of the price sample, Sec. 4 ("one year of daily data", 2021).
EXP4_START = "2021-01-01"
EXP4_END = "2021-12-31"
# Rolling window length (price returns), Sec. 4.
EXP4_WINDOW = 100
# Prefix length (symbols), Sec. 4.
EXP4_LENGTH = 1
# Confidence levels of the test (probabilities), Fig. 6.
EXP4_CONFIDENCE_LEVELS = (0.95, 0.99, 0.999)
# (asset, symbol, Dataloader source); the paper does not specify its data provider.
EXP4_ASSETS = (
    ("CAC 40", "^FCHI", "yahoo"),
    ("Russell 2000", "^RUT", "yahoo"),
    ("Perficient", "PRFT", "massive"),
    ("BTC/USD", "X:BTCUSD", "massive"),
)
# Second BTC/USD quote source, used to measure the sensitivity to the data provider.
EXP4_SOURCE_CHECK = ("BTC/USD (Yahoo quotes)", "BTC-USD", "yahoo")
# Rejection shares (% of dates) stated in Sec. 4, one row per asset of EXP4_ASSETS at
# EXP4_CONFIDENCE_LEVELS (None: not stated).
EXP4_PAPER_REJECTION = (
    (60.8, 31.0, 4.4),
    (0.0, 0.0, 0.0),
    (57.0, 15.2, None),
    (4.2, None, None),
)
# Heights of the threshold lines read from Fig. 6 (bits), at EXP4_CONFIDENCE_LEVELS.
EXP4_PAPER_THRESHOLDS = (0.0432, 0.0664, 0.0997)
# First estimation date of each panel of Fig. 6 (ISO date), same order as EXP4_ASSETS.
EXP4_PAPER_FIRST_DATE = ("2021-05-26", "2021-05-27", "2021-05-27", "2021-04-11")
# Sub-periods (label, first day, last day) of the comparison of CAC 40 and Perficient made in
# Sec. 4: June and late October 2021; the paper does not give the exact days of "late October".
EXP4_RANKING_PERIODS = (
    ("June", "2021-06-01", "2021-06-30"),
    ("late October", "2021-10-15", "2021-10-31"),
)

# Resolution of the rejection shares stated in Sec. 4: half a unit of the last digit (% of dates).
EXP4_SHARE_RESOLUTION = 0.05

# --- Verdicts ----------------------------------------------------------------
# Relative difference up to which a value counts as reproduced (fraction of the paper value);
# replication criterion, not part of the paper.
VERDICT_CLOSE = 0.10
# Relative difference above which a value counts as not reproduced (fraction of the paper value);
# replication criterion, not part of the paper.
VERDICT_MATERIAL = 0.50
