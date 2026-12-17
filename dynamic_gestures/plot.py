#!/usr/bin/env python3
"""
Plot a confusion matrix from a CSV with actual labels in the first column
and predicted labels in the header row.

Usage:
    python plot.py confusion_matix.csv
    python plot.py confusion_matix.csv --normalize none --out counts.png
    python plot.py confusion_matix.csv --metrics per_class_metrics.csv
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
            f"Warning: predicted labels appear more than once: {duplicated}. Their columns are summed.", file=sys.stderr
        )
        df = df.T.groupby(level=0, sort=False).sum().T

    # One shared label order (predicted order first) so the matrix is square.
    labels = list(dict.fromkeys(list(df.columns) + list(df.index)))
    missing_rows = [label for label in labels if label not in df.index]
    if missing_rows:
        print(f"Note: no actual samples for {', '.join(missing_rows)}. Their rows are zero.", file=sys.stderr)
    return df.reindex(index=labels, columns=labels, fill_value=0.0)


def normalize(counts, mode):
    values = counts.to_numpy(dtype=float)
    if mode == "none":
        return values
    axis = 1 if mode == "row" else 0
    totals = values.sum(axis=axis, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(totals > 0, values / totals, np.nan)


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


def plot_matrix(counts, values, mode, accuracy, out_path, dpi, show):
    labels = list(counts.index)
    n = len(labels)
    side = max(8.0, 0.36 * n + 2.5)
    fig, ax = plt.subplots(figsize=(side, side * 0.92))

    cmap = matplotlib.colormaps["Blues"].copy()
    cmap.set_bad("#e6e6e6")
    vmax = 1.0 if mode != "none" else max(float(counts.to_numpy().max()), 1.0)
    image = ax.imshow(np.ma.masked_invalid(values), cmap=cmap, vmin=0, vmax=vmax)

    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlabel("Predicted gesture")
    ax.set_ylabel("Actual gesture")

    raw = counts.to_numpy()
    font = 6 if n > 30 else 8
    for i in range(n):
        for j in range(n):
            if raw[i, j] > 0:
                color = "white" if values[i, j] > 0.55 * vmax else "black"
                ax.text(j, i, f"{int(raw[i, j])}", ha="center", va="center", fontsize=font, color=color)

    colorbar = fig.colorbar(image, ax=ax, fraction=0.035, pad=0.02)
    colorbar.set_label(MODE_LABELS[mode])

    subtitle = "Numbers are counts."
    if mode != "none":
        subtitle += f" Color shows the {MODE_LABELS[mode]}."
    ax.set_title(f"Confusion matrix: {int(raw.sum())} samples, accuracy {accuracy:.1%}\n{subtitle}", fontsize=11)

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
    parser.add_argument("--dpi", type=int, default=200, help="Output resolution")
    parser.add_argument("--show", action="store_true", help="Open the figure in a window")
    args = parser.parse_args()

    counts = load_matrix(args.csv_path)
    values = normalize(counts, args.normalize)
    metrics = class_metrics(counts)

    total = counts.to_numpy().sum()
    accuracy = np.trace(counts.to_numpy()) / total if total else float("nan")
    print(f"Classes: {len(counts)}   Samples: {int(total)}   Accuracy: {accuracy:.3f}")

    print("\nLargest off-diagonal confusions (actual -> predicted: count)")
    for actual, predicted, count in top_confusions(counts):
        print(f"  {actual} -> {predicted}: {count}")

    if args.metrics:
        metrics.to_csv(args.metrics, index=False, float_format="%.4f")
        print(f"\nPer-class metrics saved to {args.metrics}")

    plot_matrix(counts, values, args.normalize, accuracy, args.out, args.dpi, args.show)
    print(f"Confusion matrix saved to {args.out}")


if __name__ == "__main__":
    main()
