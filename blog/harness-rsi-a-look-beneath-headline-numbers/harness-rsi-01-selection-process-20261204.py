"""Reproduce the blog's null example, selection calculations, and figures.

All 30 candidates have the same known mean. Noise is independent across all
90 runs. The seed is the date of this revision and was fixed before inspecting
the sample. This is an illustration, not data from a published experiment.

Dependencies: numpy, scipy, matplotlib. Outputs are written beside this script.
"""
from pathlib import Path
import csv
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.integrate import quad
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent
SEED = 20261204
N = 30
REPEATS = 3
TRUE_SCORE = 70.0
RUN_SD = 4.5
rng = np.random.default_rng(SEED)
runs = rng.normal(TRUE_SCORE, RUN_SD, (N, REPEATS))
means = runs.mean(axis=1)
running_best = np.maximum.accumulate(means)
winner = int(np.argmax(means))
mean_sd = RUN_SD / np.sqrt(REPEATS)
expected_zmax = quad(
    lambda z: z * N * norm.pdf(z) * norm.cdf(z) ** (N - 1), -12, 12
)[0]

def sidak(p, n=N):
    return float(-np.expm1(n * np.log1p(-p)))

sample_raw_p = float(norm.sf((means[winner] - TRUE_SCORE) / mean_sd))
summary = {
    'purpose': 'Illustrative null simulation, not a paper-specific bias estimate',
    'seed': SEED,
    'candidates': N,
    'runs_per_candidate': REPEATS,
    'known_true_score': TRUE_SCORE,
    'known_run_sd': RUN_SD,
    'mean_sd': float(mean_sd),
    'winner_candidate': winner + 1,
    'winner_mean': float(means[winner]),
    'expected_max_of_30_single_runs': float(TRUE_SCORE + RUN_SD * expected_zmax),
    'expected_max_of_30_three_run_means': float(TRUE_SCORE + mean_sd * expected_zmax),
    'illustrative_raw_p_0_01_sidak': sidak(.01),
    'illustrative_raw_p_0_01_bonferroni': min(1., N * .01),
    'family_false_positive_probability_at_unadjusted_0_05': sidak(.05),
    'bonferroni_raw_threshold_for_family_alpha_0_05': .05 / N,
    'sidak_raw_threshold_for_family_alpha_0_05': float(-np.expm1(np.log1p(-.05) / N)),
    'plotted_winner_one_sided_raw_p': sample_raw_p,
    'plotted_winner_one_sided_sidak_p': sidak(sample_raw_p),
}
(ROOT / 'selection-process-calculations.json').write_text(json.dumps(summary, indent=2) + '\n')
with (ROOT / 'selection-process-data.csv').open('w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['candidate', 'run_1', 'run_2', 'run_3', 'mean', 'best_so_far', 'selected'])
    for i in range(N):
        writer.writerow([i + 1, *runs[i], means[i], running_best[i], int(i == winner)])

# Independent numerical check of the expected maximum: integrate its survival
# function, splitting at zero, rather than its density.
expected_zmax_tail = (
    quad(lambda z: -np.expm1(N * norm.logcdf(z)), 0, 12)[0]
    - quad(lambda z: norm.cdf(-z) ** N, 0, 12)[0]
)
assert abs(expected_zmax - expected_zmax_tail) < 1e-8
assert abs(sidak(.01) - (1 - .99 ** N)) < 1e-12
assert np.all(np.diff(running_best) >= 0)
assert np.isclose(running_best[-1], means.max())

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 12,
    'svg.fonttype': 'none',
    'svg.hashsalt': 'harness-rsi-selection-20261204',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.spines.left': False,
    'axes.spines.bottom': False,
    'axes.labelcolor': '#30383e',
    'xtick.color': '#4b555d',
    'ytick.color': '#4b555d',
    'savefig.facecolor': 'white',
})

def plot(mobile=False):
    fig, ax = plt.subplots(figsize=(5.25, 5.6) if mobile else (10.8, 5.4))
    fig.subplots_adjust(left=.14 if mobile else .085, right=.96,
                        bottom=.23 if mobile else .25, top=.79 if mobile else .84)
    x = np.arange(1, N + 1)
    ax.set_axisbelow(True)
    ax.grid(axis='y', color='#e4e7e9', linewidth=.8)
    ax.axhline(TRUE_SCORE, color='#39444d', linestyle=(0, (5, 4)), linewidth=1.4, zorder=1)
    ax.scatter(x, means, s=29 if mobile else 38, color='#9aa5ad', edgecolors='white',
               linewidths=.7, zorder=3)
    ax.step(x, running_best, where='post', color='#b3263a', linewidth=2.3, zorder=2)
    ax.scatter([winner + 1], [means[winner]], s=85 if mobile else 110,
               color='#b3263a', edgecolors='white', linewidths=1.2, zorder=4)
    ax.annotate(f'Only this winner is reported\n{means[winner]:.1f}%',
                xy=(winner + 1, means[winner]), xytext=(13, 76.6),
                fontsize=11 if mobile else 12, fontweight='bold', color='#9c2033',
                ha='left', va='top',
                arrowprops={'arrowstyle': '-', 'color': '#9c2033', 'lw': 1.1,
                            'connectionstyle': 'angle3,angleA=0,angleB=90'})
    ax.set_xlim(.4, 30.7)
    ax.set_ylim(64, 77.4)
    ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
    ax.set_yticks([64, 66, 68, 70, 72, 74, 76])
    ax.set_xlabel('Candidate evaluated', labelpad=9)
    ax.set_ylabel('Score (%)', labelpad=9)
    ax.tick_params(axis='both', which='both', length=0, pad=6)
    handles = [
        Line2D([], [], marker='o', linestyle='None', color='#9aa5ad', markersize=6,
               label='Each candidate’s 3-run average'),
        Line2D([], [], color='#b3263a', linewidth=2.3, label='Highest score seen so far'),
        Line2D([], [], color='#39444d', linestyle=(0, (5, 4)), linewidth=1.4,
               label='True score: 70%'),
    ]
    ax.legend(handles=handles, loc='lower left', bbox_to_anchor=(-.01, 1.03),
              frameon=False, ncol=1 if mobile else 3, fontsize=10.5 if mobile else 11,
              handlelength=2, borderaxespad=0, columnspacing=1.6)
    footer = ('Simulation: all candidates have the same true score.\n'
              '30 candidates × 3 runs; noise SD 4.5 points/run. Seed 20261204.')
    fig.text(.14 if mobile else .085, .025, footer, ha='left', va='bottom',
             fontsize=8 if mobile else 10, color='#5c656d', linespacing=1.5)
    basename = 'selection-process-sm' if mobile else 'selection-process'
    fig.savefig(ROOT / f'{basename}.svg', metadata={'Date': None})
    fig.savefig(ROOT / f'{basename}.png', dpi=150, metadata={'Software': 'matplotlib'})
    plt.close(fig)

plot()
plot(mobile=True)
print(json.dumps(summary, indent=2))
