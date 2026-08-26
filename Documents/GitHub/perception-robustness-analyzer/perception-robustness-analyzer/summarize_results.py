import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


RESULTS_DIR = Path("results")
CSV_PATH = RESULTS_DIR / "robustness_results.csv"


# ---------------------------------------------------
# Load experiment results
# ---------------------------------------------------

df = pd.read_csv(CSV_PATH)

print("\nRaw experiment results:")
print(df)


# ---------------------------------------------------
# Calculate average performance by corruption
# ---------------------------------------------------

summary = (
    df.groupby("condition")
    .agg(
        avg_pixel_agreement=("pixel_agreement", "mean"),
        avg_mean_iou=("mean_iou", "mean"),
    )
    .reset_index()
)


summary = summary.sort_values(
    by="avg_mean_iou",
    ascending=False
)


print("\nAverage robustness by condition:")
print(summary.to_string(index=False))


# ---------------------------------------------------
# Save summary CSV
# ---------------------------------------------------

summary_path = RESULTS_DIR / "robustness_summary.csv"

summary.to_csv(
    summary_path,
    index=False
)

print(f"\nSaved summary to: {summary_path}")


# ---------------------------------------------------
# Create Mean IoU chart
# ---------------------------------------------------

plt.figure(figsize=(9, 5))

bars = plt.bar(
    summary["condition"],
    summary["avg_mean_iou"]
)

plt.title(
    "Semantic Segmentation Robustness Under Visual Degradation"
)

plt.xlabel("Input Condition")
plt.ylabel("Average Mean IoU (%)")

plt.ylim(0, 100)


for bar, value in zip(
    bars,
    summary["avg_mean_iou"]
):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 1,
        f"{value:.1f}%",
        ha="center"
    )


plt.tight_layout()

chart_path = RESULTS_DIR / "robustness_summary.png"

plt.savefig(
    chart_path,
    dpi=200,
    bbox_inches="tight"
)

print(f"Saved chart to: {chart_path}")

plt.show()