"""Sequence diagram for Stage 5 A2A request flow (Bài Tập 5.1).

Vẽ sequence diagram cho luồng request qua toàn bộ hệ thống distributed agents.

Chạy:
    uv run python sequence_diagram.py
"""

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe

# --------------------------------------------------------------------------- #
# Data: actors and steps
# --------------------------------------------------------------------------- #

ACTORS = [
    "Client",
    "Customer\nAgent\n:10100",
    "Registry\n:10000",
    "Law Agent\n:10101",
    "Tax Agent\n:10102",
    "Compliance\nAgent\n:10103",
]

# Each step: (from_idx, to_idx, label, style)
#   style: "call" | "return" | "internal"
STEPS = [
    # Client → Customer Agent
    (0, 1, "POST /message\n(question)", "call"),
    # Customer Agent → Registry
    (1, 2, "GET /discover/legal_question", "call"),
    (2, 1, "endpoint: :10101", "return"),
    # Customer Agent → Law Agent
    (1, 3, "A2A delegate\n(question, trace_id)", "call"),
    # Law Agent internal: analyze_law
    (3, 3, "analyze_law()\n[LLM call]", "internal"),
    # Law Agent → Registry ×2
    (3, 2, "GET /discover/tax_question", "call"),
    (2, 3, "endpoint: :10102", "return"),
    (3, 2, "GET /discover/compliance_question", "call"),
    (2, 3, "endpoint: :10103", "return"),
    # Parallel dispatch to Tax + Compliance
    (3, 4, "A2A delegate\n(parallel)", "call"),
    (3, 5, "A2A delegate\n(parallel)", "call"),
    # Tax Agent internal
    (4, 4, "tax analysis\n[LLM call]", "internal"),
    # Compliance Agent internal
    (5, 5, "compliance analysis\n[LLM call]", "internal"),
    # Returns
    (4, 3, "tax_result", "return"),
    (5, 3, "compliance_result", "return"),
    # Law Agent aggregate
    (3, 3, "aggregate()\n[LLM call]", "internal"),
    # Law Agent → Customer Agent
    (3, 1, "final_answer", "return"),
    # Customer Agent internal
    (1, 1, "format response\n[LLM call]", "internal"),
    # Customer Agent → Client
    (1, 0, "HTTP 200\n(comprehensive answer)", "return"),
]

# --------------------------------------------------------------------------- #
# Layout constants
# --------------------------------------------------------------------------- #

N = len(ACTORS)
X_SPACING = 2.2          # horizontal gap between actors
Y_START = 0.0            # top of lifelines
Y_STEP = 0.55            # vertical step per message
LIFELINE_EXTRA = 0.8     # extra below last step

FIG_W = X_SPACING * (N - 1) + 3.0
FIG_H = len(STEPS) * Y_STEP + 3.5

COLORS = {
    "call": "#2563EB",      # blue
    "return": "#16A34A",    # green
    "internal": "#7C3AED",  # purple
}

ACTOR_BOX_W = 1.7
ACTOR_BOX_H = 0.55

# --------------------------------------------------------------------------- #
# Draw
# --------------------------------------------------------------------------- #

fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, X_SPACING * (N - 1) + 0.5)
ax.set_ylim(-(len(STEPS) * Y_STEP + LIFELINE_EXTRA + 0.3), 1.2)
ax.axis("off")
fig.patch.set_facecolor("#F8FAFC")
ax.set_facecolor("#F8FAFC")

xs = [i * X_SPACING for i in range(N)]
lifeline_bottom = -(len(STEPS) * Y_STEP + LIFELINE_EXTRA)

# --- Actor boxes + lifelines ---
for i, (x, name) in enumerate(zip(xs, ACTORS)):
    # top box
    box = mpatches.FancyBboxPatch(
        (x - ACTOR_BOX_W / 2, 0.35),
        ACTOR_BOX_W, ACTOR_BOX_H,
        boxstyle="round,pad=0.06",
        facecolor="#1E3A5F", edgecolor="#0F2540", linewidth=1.5,
    )
    ax.add_patch(box)
    ax.text(x, 0.625, name, ha="center", va="center",
            fontsize=7.5, fontweight="bold", color="white",
            multialignment="center")

    # bottom box (mirror)
    box2 = mpatches.FancyBboxPatch(
        (x - ACTOR_BOX_W / 2, lifeline_bottom - ACTOR_BOX_H),
        ACTOR_BOX_W, ACTOR_BOX_H,
        boxstyle="round,pad=0.06",
        facecolor="#1E3A5F", edgecolor="#0F2540", linewidth=1.5,
    )
    ax.add_patch(box2)
    ax.text(x, lifeline_bottom - ACTOR_BOX_H / 2, name,
            ha="center", va="center",
            fontsize=7.5, fontweight="bold", color="white",
            multialignment="center")

    # lifeline dashes
    ax.plot([x, x], [0.35, lifeline_bottom],
            color="#94A3B8", linewidth=1, linestyle="--", zorder=0)

# --- Messages ---
for step_i, (src, dst, label, style) in enumerate(STEPS):
    y = -(step_i * Y_STEP + 0.3)
    x_src = xs[src]
    x_dst = xs[dst]
    color = COLORS[style]

    if style == "internal":
        # Self-loop: small rectangle on the lifeline
        loop_w, loop_h = 0.35, 0.22
        rect = mpatches.FancyBboxPatch(
            (x_src, y - loop_h),
            loop_w, loop_h,
            boxstyle="round,pad=0.03",
            facecolor="#EDE9FE", edgecolor=color, linewidth=1.2,
        )
        ax.add_patch(rect)
        ax.text(x_src + loop_w + 0.07, y - loop_h / 2, label,
                ha="left", va="center", fontsize=6.5, color=color,
                multialignment="left")
    else:
        # Arrow between two actors
        is_return = (style == "return")
        lw = 1.4
        arrowprops = dict(
            arrowstyle="->" if not is_return else "->",
            color=color,
            lw=lw,
            linestyle="dashed" if is_return else "solid",
        )
        ax.annotate(
            "", xy=(x_dst, y), xytext=(x_src, y),
            arrowprops=arrowprops,
        )

        # Label above the arrow
        mid_x = (x_src + x_dst) / 2
        offset_y = 0.10
        ax.text(mid_x, y + offset_y, label,
                ha="center", va="bottom", fontsize=6.5,
                color=color, fontweight="bold" if not is_return else "normal",
                multialignment="center",
                path_effects=[pe.withStroke(linewidth=2, foreground="#F8FAFC")])

        # Step number on the left margin
        ax.text(-0.45, y, str(step_i + 1),
                ha="center", va="center", fontsize=6, color="#64748B")

# --- Parallel bracket ---
# Steps 9 and 10 (index 9,10) are the parallel dispatches
par_steps = [9, 10]
par_y_top = -(par_steps[0] * Y_STEP + 0.15)
par_y_bot = -(par_steps[-1] * Y_STEP + 0.45)
ax.annotate(
    "", xy=(xs[3] - 0.05, par_y_bot),
    xytext=(xs[3] - 0.05, par_y_top),
    arrowprops=dict(arrowstyle="-", color="#F59E0B", lw=2),
)
ax.text(xs[3] - 0.18, (par_y_top + par_y_bot) / 2,
        "parallel", ha="right", va="center",
        fontsize=6.5, color="#F59E0B", fontstyle="italic", rotation=90)

# --- Title ---
ax.text(
    (xs[0] + xs[-1]) / 2, 1.1,
    "Stage 5 — A2A Distributed System: Request Sequence Diagram",
    ha="center", va="center", fontsize=11, fontweight="bold", color="#0F172A",
)

# --- Legend ---
legend_elements = [
    mpatches.Patch(facecolor=COLORS["call"], label="HTTP/A2A call"),
    mpatches.Patch(facecolor=COLORS["return"], label="Response / return"),
    mpatches.Patch(facecolor=COLORS["internal"], label="Internal LLM step"),
]
ax.legend(handles=legend_elements, loc="lower right",
          fontsize=7.5, framealpha=0.9, edgecolor="#CBD5E1")

plt.tight_layout()
out_path = "sequence_diagram.png"
plt.savefig(out_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
print(f"Saved: {out_path}")
plt.show()
