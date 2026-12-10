"""
Draw the number of documents per State, for the dataset card.

One horizontal bar per State, sorted from the largest to the smallest.
Each bar has two parts: the paragraphs and the verdicts.

Run with:  python plot_corpus.py
The figure is saved in images/documents_per_state.svg
"""

import os

import matplotlib.pyplot as plt

from load_corpus import ds

OUTPUT_FILE = "images/documents_per_state.svg"
PARAGRAPH_COLOR = "#257de0"  # blue
VERDICT_COLOR = "#f47230"    # orange
TEXT_COLOR = "#191919"
GRID_COLOR = "#e0e0e0"

# Count the paragraphs and the verdicts of each State
counts = {}
for row in ds:
    if row["country"] not in counts:
        counts[row["country"]] = {"paragraph": 0, "verdict": 0}
    counts[row["country"]][row["type"]] += 1

# Sort the States by number of documents, the largest first
states = sorted(counts, key=lambda s: counts[s]["paragraph"] + counts[s]["verdict"],
                reverse=True)
paragraphs = [counts[s]["paragraph"] for s in states]
verdicts = [counts[s]["verdict"] for s in states]

# Keep the text as text in the SVG file (not as drawn shapes)
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.size"] = 10

fig, ax = plt.subplots(figsize=(8, 7.5))
fig.patch.set_facecolor("white")

# The first State at the top: y positions go from 0 (top) to 24 (bottom)
y = range(len(states))
# A white edge leaves a thin gap between the two parts of a bar
ax.barh(y, paragraphs, height=0.6, color=PARAGRAPH_COLOR, label="Paragraphs",
        edgecolor="white", linewidth=1.5)
ax.barh(y, verdicts, left=paragraphs, height=0.6, color=VERDICT_COLOR,
        label="Verdicts", edgecolor="white", linewidth=1.5)
ax.invert_yaxis()

# The total at the end of each bar
for i, state in enumerate(states):
    total = paragraphs[i] + verdicts[i]
    ax.text(total + 60, i, f"{total:,}", va="center", color=TEXT_COLOR, fontsize=9)

ax.set_yticks(list(y))
ax.set_yticklabels(states, color=TEXT_COLOR)
ax.set_xlabel("Number of documents", color=TEXT_COLOR)
ax.set_title("Documents per State (50,177 in total)", loc="left",
             color=TEXT_COLOR, fontsize=12, pad=28)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False,
          labelcolor=TEXT_COLOR)

# A light vertical grid behind the bars, and no box around the chart
ax.set_axisbelow(True)
ax.grid(axis="x", color=GRID_COLOR, linewidth=0.8)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID_COLOR)
ax.tick_params(colors=TEXT_COLOR, length=0)
ax.set_xlim(0, max(p + v for p, v in zip(paragraphs, verdicts)) * 1.1)
# Write the axis numbers like the totals: "1,000" instead of "1000"
ax.xaxis.set_major_formatter(lambda value, position: f"{value:,.0f}")

os.makedirs("images", exist_ok=True)
fig.tight_layout()
fig.savefig(OUTPUT_FILE)
print(f"Saved {OUTPUT_FILE}")
