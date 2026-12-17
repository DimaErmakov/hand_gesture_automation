#!/usr/bin/env python3
"""
Plot a confusion matrix from a CSV with actual labels in the first column
and predicted labels in the header row.

A class is left out of the matrix and the metrics CSV when:
  - it has no actual samples (its row is empty), or
  - it has no correct predictions (its diagonal entry is 0).

Rates are computed from the full matrix before classes are removed, so the
values for the classes that remain are not distorted. Use --keep-all to
include every class.

Usage:
    python plot.py confusion_matrix.csv
    python plot.py confusion_matrix.csv --normalize none --out counts.png
    python plot.py confusion_matrix.csv --metrics per_class_metrics.csv
    python plot.py confusion_matrix.csv --keep-all
"""

import argparse
import sys

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

MODE_LABELS = {
    "row": "row-normalized rate (recall)",
    "col": "column-normalized rate (precision)",
    "none": "count",
}


def load_matrix(path):
    df = pd.read_csv(path, index_col=0)
    df.index = df.index.astype(str).str.strip()
    df.columns = df.columns.astype(str).str.strip()

    numeric = df.apply(pd.to_numeric, errors="coerce")
    if numeric.isna().any().any():
        bad_rows = list(df.index[numeric.isna().any(axis=1)])
        raise ValueError(f"Empty or non-numeric cells in rows: {bad_rows}")
    df = numeric.astype(float)

    if df.index.duplicated().any():
        duplicated = df.index[df.index.duplicated()].unique().tolist()
        print(f"Warning: actual labels appear more than once: {duplicated}. Their rows are summed.", file=sys.stderr)
        df = df.groupby(level=0, sort=False).sum()

    if df.columns.duplicated().any():
        duplicated = df.columns[df.columns.duplicated()].unique().tolist()
        print(
            f"Warning: predicted labels appear more than once: {duplicated}. Their columns are summed.",
            file=sys.stderr,
        )
        df = df.T.groupby(level=0, sort=False).sum().T

    # One shared label order (predicted order first) so the matrix is square.
    labels = list(dict.fromkeys(list(df.columns) + list(df.index)))
    return df.reindex(index=labels, columns=labels, fill_value=0.0)


def normalize(counts, mode):
    values = counts.to_numpy(dtype=float)
    if mode == "none":
        rates = values
    else:
        axis = 1 if mode == "row" else 0
        totals = values.sum(axis=axis, keepdims=True)
        with np.errstate(divide="ignore", invalid="ignore"):
            rates = np.where(totals > 0, values / totals, np.nan)
    return pd.DataFrame(rates, index=counts.index, columns=counts.columns)


def exclusion_reasons(counts):
    cm = counts.to_numpy(dtype=float)
    actual = cm.sum(axis=1)
    correct = np.diag(cm)
    reasons = {}
    for i, label in enumerate(counts.index):
        if actual[i] == 0:
            reasons[label] = "no actual samples"
        elif correct[i] == 0:
            reasons[label] = "no correct predictions"
    return reasons


def class_metrics(counts):
    cm = counts.to_numpy(dtype=float)
    true_positive = np.diag(cm)
    actual = cm.sum(axis=1)
    predicted = cm.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.where(predicted > 0, true_positive / predicted, np.nan)
        recall = np.where(actual > 0, true_positive / actual, np.nan)
        f1 = np.where(precision + recall > 0, 2 * precision * recall / (precision + recall), np.nan)
    return pd.DataFrame(
        {
            "class": counts.index,
            "actual": actual.astype(int),
            "predicted": predicted.astype(int),
            "correct": true_positive.astype(int),
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
    )


def top_confusions(counts, k=10):
    arr = counts.to_numpy(dtype=float).copy()
    np.fill_diagonal(arr, 0)
    pairs = []
    for flat_index in np.argsort(arr, axis=None)[::-1][:k]:
        i, j = np.unravel_index(flat_index, arr.shape)
        if arr[i, j] > 0:
            pairs.append((counts.index[i], counts.columns[j], int(arr[i, j])))
    return pairs


def plot_matrix(counts, values, mode, title_lines, out_path, dpi, show):
    labels = list(counts.index)
    n = len(labels)
    side = max(8.0, 0.36 * n + 2.5)
    fig, ax = plt.subplots(figsize=(side, side * 0.92))

    cmap = matplotlib.colormaps["Blues"].copy()
    cmap.set_bad("#e6e6e6")
    raw = counts.to_numpy()
    shown = values.to_numpy(dtype=float)
    vmax = 1.0 if mode != "none" else max(float(raw.max()), 1.0)
    image = ax.imshow(np.ma.masked_invalid(shown), cmap=cmap, vmin=0, vmax=vmax)

    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlabel("Predicted gesture")
    ax.set_ylabel("Actual gesture")

    font = 6 if n > 30 else 8
    for i in range(n):
        for j in range(n):
            if raw[i, j] > 0:
                color = "white" if shown[i, j] > 0.55 * vmax else "black"
                ax.text(j, i, f"{int(raw[i, j])}", ha="center", va="center", fontsize=font, color=color)

    colorbar = fig.colorbar(image, ax=ax, fraction=0.035, pad=0.02)
    colorbar.set_label(MODE_LABELS[mode])
    ax.set_title("\n".join(title_lines), fontsize=11)

    fig.tight_layout()
    fig.savefig(out_path, dpi=dpi, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Plot a confusion matrix from a CSV file.")
    parser.add_argument("csv_path", help="Confusion matrix CSV (actual labels in column 1, predicted labels in header)")
    parser.add_argument("--out", default="confusion_matrix.png", help="Output PNG path")
    parser.add_argument(
        "--normalize",
        choices=["row", "col", "none"],
        default="row",
        help="row: each actual class sums to 1. col: each predicted class sums to 1. none: raw counts",
    )
    parser.add_argument("--metrics", default=None, help="Optional CSV path for per-class precision, recall, and F1")
    parser.add_argument(
        "--keep-all",
        action="store_true",
        help="Include classes with no actual samples or no correct predictions",
    )
    parser.add_argument("--dpi", type=int, default=200, help="Output resolution")
    parser.add_argument("--show", action="store_true", help="Open the figure in a window")
    args = parser.parse_args()

    full = load_matrix(args.csv_path)
    total = full.to_numpy().sum()
    if total == 0:
        sys.exit("The matrix has no samples.")

    excluded = {} if args.keep_all else exclusion_reasons(full)
    keep = [label for label in full.index if label not in excluded]
    if not keep:
        sys.exit("Every class was excluded. Re-run with --keep-all to plot the full matrix.")

    # Statistics use all samples. Excluded classes are removed only from the display.
    accuracy_all = np.trace(full.to_numpy()) / total
    shown_counts = full.loc[keep, keep]
    shown_correct = np.trace(shown_counts.to_numpy())
    shown_actual = full.loc[keep].to_numpy().sum()
    accuracy_shown = shown_correct / shown_actual if shown_actual else float("nan")
    shown_values = normalize(full, args.normalize).loc[keep, keep]

    print(f"Classes: {len(full)} total, {len(keep)} shown   Samples: {int(total)}")
    print(f"Accuracy, all samples: {accuracy_all:.3f}")
    print(f"Accuracy, samples of shown classes: {accuracy_shown:.3f}")

    if excluded:
        print("\nExcluded classes (left out of the matrix and metrics CSV):")
        for label, reason in excluded.items():
            print(f"  {label}: {reason}")

    print("\nLargest off-diagonal confusions, all samples (actual -> predicted: count)")
    for actual, predicted, count in top_confusions(full):
        note = "  [involves excluded class]" if actual in excluded or predicted in excluded else ""
        print(f"  {actual} -> {predicted}: {count}{note}")

    if args.metrics:
        metrics = class_metrics(full)
        metrics = metrics[metrics["class"].isin(keep)]
        metrics.to_csv(args.metrics, index=False, float_format="%.4f")
        print(f"\nPer-class metrics saved to {args.metrics}")

    title_lines = [f"Confusion matrix: {int(total)} samples, accuracy {accuracy_all:.1%}"]
    if excluded:
        title_lines.append(f"Showing {len(keep)} of {len(full)} classes.")
    if args.normalize == "none":
        title_lines.append("Numbers are counts.")
    else:
        title_lines.append(f"Numbers are counts. Color shows the {MODE_LABELS[args.normalize]}.")

    plot_matrix(shown_counts, shown_values, args.normalize, title_lines, args.out, args.dpi, args.show)
    print(f"Confusion matrix saved to {args.out}")


if __name__ == "__main__":
    main()
