"""Render a local benchmark comparison; no structures or experimental claims."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('benchmark', type=Path)
    args = parser.parse_args()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from sklearn.metrics import roc_curve
    root = args.benchmark
    matched = pd.read_csv(root / 'expanded_match/matched_controls.csv')
    old = pd.read_csv(root / 'expanded_match/historical_controls.csv')
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), layout='constrained')
    for x, (frame, title) in enumerate([(old, 'Original controls'), (matched, 'Property-matched controls')]):
        for label, dx, color, name in [(1, -.16, '#247a9b', 'Known actives'), (0, .16, '#df9456', 'Presumed decoys')]:
            values = frame.loc[frame.label == label, 'mw'].to_numpy()
            jitter = np.random.default_rng(42 + label).uniform(-.06, .06, len(values))
            axes[0].scatter(x + dx + jitter, values, s=20, alpha=.65, color=color,
                            label=name if x == 0 else None)
            axes[0].plot([x + dx - .10, x + dx + .10], [np.median(values)] * 2, color=color, lw=3)
    axes[0].set(xticks=[0, 1], xticklabels=['Original', 'Matched'], ylabel='Molecular weight (Da)',
                title='Removing the size imbalance')
    axes[0].legend(frameon=False)
    export = root / 'gpu_evidence'
    if (export / 'decision.json').exists():
        decision = json.loads((export / 'decision.json').read_text())
        fresh = pd.read_csv(export / 'evidence.csv')
        for frame, title, color in [(old, 'Original GNINA', '#828282'), (fresh, 'Matched GNINA', '#247a9b')]:
            fpr, tpr, _ = roc_curve(frame.label, frame.cnnaffinity)
            axes[1].plot(fpr, tpr, label=title, color=color, lw=2)
        axes[1].plot([0, 1], [0, 1], '--', color='#aaaaaa', lw=1)
        axes[1].set(xlabel='False positive rate', ylabel='True positive rate',
                    title=f"Matched AUC: {decision['control_auc']:.3f}")
        axes[1].legend(frameon=False, loc='lower right')
    else:
        report = json.loads((root / 'expanded_match/report.json').read_text())
        props = list(report['matched_descriptors'])
        positions = np.arange(len(props))
        for offset, source, label, color in [(-.18, 'historical_descriptors', 'Original', '#828282'),
                                             (.18, 'matched_descriptors', 'Matched', '#247a9b')]:
            values = [max(report[source][p]['auc_higher_first'], 1-report[source][p]['auc_higher_first']) for p in props]
            axes[1].bar(positions + offset, values, width=.36, label=label, color=color)
        axes[1].axhline(.5, color='#aaaaaa', ls='--')
        axes[1].set(xticks=positions, xticklabels=['MW', 'logP', 'HBD', 'HBA', 'Rot. bonds'],
                    ylim=(0, 1), ylabel='Best-direction single-descriptor AUC', title='Descriptor shortcuts before GPU evaluation')
        axes[1].legend(frameon=False)
    fig.suptitle('LUMEN benchmark-v2: 20 reused actives + 40 matched presumed decoys', fontsize=12)
    stem = 'benchmark_comparison' if (export / 'decision.json').exists() else 'composition_comparison'
    fig.savefig(root / (stem + '.png'), dpi=180)
    fig.savefig(root / (stem + '.svg'))
    plt.close(fig)


if __name__ == '__main__':
    main()
