"""
Draw the results of Week 3: the Week 2 pipeline against the local LLM.

Two charts side by side, from results/llm_vs_pipeline.csv (prompt v1):
- left: the accuracy on the verdicts and on the paragraphs;
- right: the number of verdicts right in each domain (20 per domain).

Run with:  python plot_llm_vs_pipeline.py
The figure is saved in images/llm_vs_pipeline.svg
"""

import csv
import os

import matplotlib.pyplot as plt

INPUT_FILE = "results/llm_vs_pipeline.csv"
OUTPUT_FILE = "images/llm_vs_pipeline.svg"
PIPELINE_COLOR = "#257de0"  # blue
LLM_COLOR = "#f47230"       # orange
TEXT_COLOR = "#191919"
GRID_COLOR = "#e0e0e0"
DOMAINS = {
    "8": "8 Education",
    "9": "9 Judicial authorities",
    "10": "10 Administration",
    "11": "11 Media",
    "12": "12 Culture",
    "13": "13 Economic and social life",
    "14": "14 Transfrontier exchanges",
}
SYSTEMS = [("pipeline_prediction", "Pipeline (distilbart-mnli-12-9)", PIPELINE_COLOR),
           ("llm_prediction", "LLM (qwen2.5:3b, prompt v1)", LLM_COLOR)]

with open(INPUT_FILE, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))


def correct(subset, column):
    """Number of rows of the subset where the system found the gold domain."""
    return sum(row[column] == row["gold_domain"] for row in subset)


# Keep the text as text in the SVG file (not as drawn shapes)
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.size"] = 10
fig, (left, right) = plt.subplots(
    1, 2, figsize=(11, 4.8), gridspec_kw={"width_ratios": [1, 1.4]})
fig.patch.set_facecolor("white")
BAR = 0.38  # height of one bar; the two bars of a group touch with a thin gap

# Left: accuracy (%) on each type of document
groups = [("verdict", "Verdicts"), ("paragraph", "Paragraphs")]
for i, (doc_type, name) in enumerate(groups):
    subset = [row for row in rows if row["type"] == doc_type]
    for j, (column, label, color) in enumerate(SYSTEMS):
        value = 100 * correct(subset, column) / len(subset)
        y = i + (j - 0.5) * BAR
        left.barh(y, value, height=BAR, color=color, edgecolor="white",
                  linewidth=1.5, label=label if i == 0 else None)
        left.text(value + 1.5, y, f"{value:.0f}%", va="center",
                  color=TEXT_COLOR, fontsize=9)
left.set_yticks(range(len(groups)))
left.set_yticklabels([f"{name}\n({sum(r['type'] == t for r in rows)} texts)"
                      for t, name in groups])
left.set_xlim(0, 100)
left.set_xlabel("Texts with the right domain (%)")
left.set_title("Accuracy on the sample", loc="left", fontsize=11)

# Right: verdicts right in each domain (out of 20)
verdicts = [row for row in rows if row["type"] == "verdict"]
for i, domain in enumerate(DOMAINS):
    subset = [row for row in verdicts if row["gold_domain"] == domain]
    for j, (column, label, color) in enumerate(SYSTEMS):
        value = correct(subset, column)
        y = i + (j - 0.5) * BAR
        right.barh(y, value, height=BAR, color=color, edgecolor="white",
                   linewidth=1.5)
        right.text(value + 0.3, y, f"{value}", va="center",
                   color=TEXT_COLOR, fontsize=9)
right.set_yticks(range(len(DOMAINS)))
right.set_yticklabels(DOMAINS.values())
right.set_xlim(0, 21.5)
right.set_xticks([0, 5, 10, 15, 20])
right.set_xlabel("Verdicts with the right domain (out of 20)")
right.set_title("Verdicts, by domain", loc="left", fontsize=11)

# The same style for the two charts: first group at the top, light grid,
# no box around the chart
for ax in (left, right):
    ax.invert_yaxis()
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID_COLOR, linewidth=0.8)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID_COLOR)
    ax.tick_params(colors=TEXT_COLOR, length=0)

fig.legend(loc="upper left", ncol=2, frameon=False, labelcolor=TEXT_COLOR,
           bbox_to_anchor=(0.01, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.93))
os.makedirs("images", exist_ok=True)
fig.savefig(OUTPUT_FILE)
print(f"Saved {OUTPUT_FILE}")
