import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os

COLORS = ["#1B2B5E", "#2A9D8F", "#E76F28", "#264653", "#E9C46A", "#F4A261"]


def analyze_excel(file_path: str, output_dir: str = "outputs/charts") -> dict:
    os.makedirs(output_dir, exist_ok=True)

    try:
        df = pd.read_csv(file_path) if file_path.endswith(".csv") else pd.read_excel(file_path)
        df.columns = df.columns.str.strip()

        result = {
            "status":     "SUCCESS",
            "shape":      {"rows": len(df), "cols": len(df.columns)},
            "columns":    list(df.columns),
            "dtypes":     {col: str(df[col].dtype) for col in df.columns},
            "statistics": {},
            "charts":     [],
            "insights":   [],
            "comparisons": []   # NEW: group comparisons for agent
        }

        numeric_cols     = df.select_dtypes(include="number").columns.tolist()
        categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

        # ── Descriptive statistics ──────────────────────────────
        if numeric_cols:
            stats = df[numeric_cols].describe().round(4)
            result["statistics"] = stats.to_dict()
            result["insights"].append(
                f"Dataset: {len(df)} patient records, "
                f"{len(df.columns)} variables measured"
            )
            for col in numeric_cols[:8]:
                mn  = df[col].mean()
                med = df[col].median()
                std = df[col].std()
                mn_val = df[col].min()
                mx_val = df[col].max()
                result["insights"].append(
                    f"{col}: mean={mn:.2f}, median={med:.2f}, "
                    f"std={std:.2f}, range={mn_val:.2f}-{mx_val:.2f}"
                )

        # ── Group comparisons (e.g. VBC vs FFS, by outcome) ────
        comparison_cols = [c for c in categorical_cols
                           if any(kw in c.lower() for kw in
                                  ["pathway", "care", "outcome", "group",
                                   "type", "level", "category", "status"])]

        for cat_col in comparison_cols[:2]:
            for num_col in numeric_cols[:4]:
                try:
                    grp = df.groupby(cat_col)[num_col].mean().round(2)
                    comparison = f"{num_col} by {cat_col}: "
                    comparison += ", ".join([f"{k}={v}" for k, v in grp.items()])
                    result["comparisons"].append(comparison)
                except Exception:
                    pass

        # ── Before/after comparisons ────────────────────────────
        baseline_cols  = [c for c in numeric_cols if "baseline" in c.lower()]
        followup_cols  = [c for c in numeric_cols if any(kw in c.lower()
                          for kw in ["followup", "follow_up", "after", "post"])]

        for b_col in baseline_cols:
            metric = b_col.replace("_baseline", "").replace("baseline_", "")
            matches = [f for f in followup_cols if metric in f.lower()]
            if matches:
                f_col = matches[0]
                b_mean = df[b_col].mean()
                f_mean = df[f_col].mean()
                change = ((f_mean - b_mean) / b_mean * 100)
                direction = "reduction" if change < 0 else "increase"
                result["comparisons"].append(
                    f"{metric}: baseline mean={b_mean:.2f}, "
                    f"follow-up mean={f_mean:.2f}, "
                    f"{abs(change):.1f}% {direction}"
                )

        # ── Categorical insights ─────────────────────────────────
        if categorical_cols:
            for col in categorical_cols[:4]:
                vc  = df[col].value_counts()
                pct = (vc / len(df) * 100).round(1)
                top = vc.index[0]
                result["insights"].append(
                    f"{col} distribution: '{top}' is most common "
                    f"({pct.iloc[0]}% of records). "
                    f"Full breakdown: {', '.join([f'{k}: {v:.1f}%' for k, v in pct.items()])}"
                )

        charts = []

        # ── Chart 1: Key metrics bar chart ──────────────────────
        if numeric_cols:
            cols_to_plot = numeric_cols[:6]
            means = df[cols_to_plot].mean()

            fig, ax = plt.subplots(figsize=(10, 5))
            bars = ax.bar(means.index, means.values,
                          color=COLORS[:len(cols_to_plot)], alpha=0.88, edgecolor="white")
            for bar, val in zip(bars, means.values):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + means.max() * 0.01,
                        f"{val:.1f}", ha="center", va="bottom",
                        fontsize=9, fontweight="bold", color="#333")
            ax.set_title("Key Metrics Overview", fontsize=13, fontweight="bold", pad=12)
            ax.set_ylabel("Mean Value", fontsize=10)
            plt.xticks(rotation=30, ha="right", fontsize=9)
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(axis="y", alpha=0.3)
            plt.tight_layout()
            path = os.path.join(output_dir, "metrics_overview.png")
            plt.savefig(path, dpi=150, bbox_inches="tight")
            plt.close()
            charts.append(path)

        # ── Chart 2: Before vs After comparison ─────────────────
        if baseline_cols and followup_cols:
            pairs = []
            for b_col in baseline_cols[:4]:
                metric = b_col.replace("_baseline", "").replace("baseline_", "")
                matches = [f for f in followup_cols if metric in f.lower()]
                if matches:
                    pairs.append((metric, df[b_col].mean(), df[matches[0]].mean()))

            if pairs:
                labels   = [p[0] for p in pairs]
                baseline = [p[1] for p in pairs]
                followup = [p[2] for p in pairs]
                x = range(len(labels))

                fig, ax = plt.subplots(figsize=(10, 5))
                ax.bar([i - 0.2 for i in x], baseline, 0.4,
                       label="Baseline", color=COLORS[0], alpha=0.85)
                ax.bar([i + 0.2 for i in x], followup, 0.4,
                       label="Follow-up", color=COLORS[1], alpha=0.85)
                ax.set_xticks(list(x))
                ax.set_xticklabels(labels, rotation=20, ha="right")
                ax.set_title("Baseline vs Follow-up Outcomes",
                             fontsize=13, fontweight="bold", pad=12)
                ax.set_ylabel("Mean Value")
                ax.legend()
                ax.spines[["top", "right"]].set_visible(False)
                ax.grid(axis="y", alpha=0.3)
                plt.tight_layout()
                path = os.path.join(output_dir, "baseline_vs_followup.png")
                plt.savefig(path, dpi=150, bbox_inches="tight")
                plt.close()
                charts.append(path)

        # ── Chart 3: Categorical distribution pie ────────────────
        if categorical_cols:
            # Pick the most meaningful categorical col (not ID or date)
            skip_kw = ["id", "date", "name", "patient"]
            good_cats = [c for c in categorical_cols
                         if not any(kw in c.lower() for kw in skip_kw)]
            if good_cats:
                col = good_cats[0]
                vc  = df[col].value_counts().head(8)
                fig, ax = plt.subplots(figsize=(9, 5))
                ax.pie(vc.values, labels=vc.index, autopct="%1.1f%%",
                       colors=COLORS[:len(vc)], startangle=90, pctdistance=0.82)
                ax.set_title(f"Distribution: {col}",
                             fontsize=13, fontweight="bold", pad=12)
                plt.tight_layout()
                path = os.path.join(output_dir, "category_distribution.png")
                plt.savefig(path, dpi=150, bbox_inches="tight")
                plt.close()
                charts.append(path)

        # ── Chart 4: Outcome trend over time ─────────────────────
        date_cols = [c for c in df.columns
                     if any(kw in c.lower() for kw in
                            ["date", "time", "month", "year", "period"])]
        if date_cols and numeric_cols:
            try:
                df["_date"] = pd.to_datetime(df[date_cols[0]], errors="coerce")
                df_sorted   = df.dropna(subset=["_date"]).sort_values("_date")
                col         = numeric_cols[0]

                fig, ax = plt.subplots(figsize=(11, 5))
                ax.plot(df_sorted["_date"], df_sorted[col],
                        color=COLORS[0], linewidth=2.5, marker="o",
                        markersize=5, markerfacecolor=COLORS[1])
                ax.fill_between(df_sorted["_date"], df_sorted[col],
                                alpha=0.12, color=COLORS[0])
                ax.set_title(f"{col} Over Time",
                             fontsize=13, fontweight="bold", pad=12)
                ax.set_ylabel(col, fontsize=10)
                ax.spines[["top", "right"]].set_visible(False)
                ax.grid(alpha=0.3)
                plt.xticks(rotation=30, ha="right", fontsize=9)
                plt.tight_layout()
                path = os.path.join(output_dir, "outcome_trend.png")
                plt.savefig(path, dpi=150, bbox_inches="tight")
                plt.close()
                charts.append(path)
            except Exception:
                pass

        # ── Chart 5: Correlation heatmap ─────────────────────────
        if len(numeric_cols) >= 3:
            fig, ax = plt.subplots(figsize=(9, 7))
            corr = df[numeric_cols[:8]].corr()
            import numpy as np
            mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
            sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
                        center=0, ax=ax, mask=mask,
                        linewidths=0.5, cbar_kws={"shrink": 0.8})
            ax.set_title("Variable Correlation Matrix",
                         fontsize=13, fontweight="bold", pad=12)
            plt.tight_layout()
            path = os.path.join(output_dir, "correlation.png")
            plt.savefig(path, dpi=150, bbox_inches="tight")
            plt.close()
            charts.append(path)

            for i in range(len(corr.columns)):
                for j in range(i + 1, len(corr.columns)):
                    val = abs(corr.iloc[i, j])
                    if val > 0.7:
                        result["insights"].append(
                            f"Strong association ({val:.2f}) between "
                            f"{corr.columns[i]} and {corr.columns[j]}"
                        )

        result["charts"] = charts
        return result

    except Exception as e:
        return {"status": "ERROR", "error": str(e)}


def format_excel_content_for_agent(analysis: dict) -> str:
    """
    Format Excel analysis as citable research findings for the Data Analyst agent.
    Structured to read like primary research data, not a data summary.
    """
    if analysis.get("status") == "ERROR":
        return f"Error reading data file: {analysis.get('error')}"

    lines = [
        f"Primary Dataset: {analysis['shape']['rows']} patient records, "
        f"{analysis['shape']['cols']} variables\n",
        f"Variables measured: {', '.join(analysis['columns'])}\n",
    ]

    if analysis["statistics"]:
        lines.append("Descriptive Statistics:")
        for col, stats in analysis["statistics"].items():
            mean = stats.get("mean", "N/A")
            std  = stats.get("std",  "N/A")
            mn   = stats.get("min",  "N/A")
            mx   = stats.get("max",  "N/A")
            cnt  = stats.get("count", "N/A")
            lines.append(
                f"  {col}: n={cnt}, mean={mean}, std={std}, "
                f"min={mn}, max={mx}"
            )
        lines.append("")

    if analysis.get("comparisons"):
        lines.append("Group Comparisons and Before/After Analysis:")
        for comp in analysis["comparisons"]:
            lines.append(f"  - {comp}")
        lines.append("")

    if analysis["insights"]:
        lines.append("Key Findings:")
        for insight in analysis["insights"]:
            lines.append(f"  - {insight}")
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        result = analyze_excel(sys.argv[1])
        print(format_excel_content_for_agent(result))
    else:
        print("Usage: python tools/excel_parser.py yourfile.xlsx")