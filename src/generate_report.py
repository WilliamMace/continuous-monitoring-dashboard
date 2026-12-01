#!/usr/bin/env python3
"""Build a simple matplotlib monthly monitoring pack from the synthetic CSVs."""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
AS_OF = date(2026, 12, 1)


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save(fig: plt.Figure, name: str) -> Path:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / name
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_compliance_by_system(rows: list[dict]) -> tuple[Path, dict]:
    latest_month = max(r["month"] for r in rows)
    latest = [r for r in rows if r["month"] == latest_month]
    labels = [r["system_id"] for r in latest]
    patch = [float(r["patch_compliance_pct"]) for r in latest]
    stig = [float(r["stig_style_compliance_pct"]) for r in latest]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    x = range(len(labels))
    width = 0.38
    ax.bar([i - width / 2 for i in x], patch, width, label="Patch compliance %", color="#1F4E79")
    ax.bar([i + width / 2 for i in x], stig, width, label="STIG-style baseline %", color="#5B9BD5")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Percent compliant")
    ax.set_title(f"Compliance by system — {latest_month} (synthetic)")
    ax.axhline(90, color="#C00000", linestyle="--", linewidth=1, label="90% target")
    ax.legend(loc="lower right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    return save(fig, "compliance_by_system.png"), {"latest_month": latest_month, "rows": latest}


def chart_compliance_trend(rows: list[dict]) -> Path:
    months = sorted({r["month"] for r in rows})
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    for sys_id in sorted({r["system_id"] for r in rows}):
        series = [float(r["stig_style_compliance_pct"]) for m in months for r in rows if r["month"] == m and r["system_id"] == sys_id]
        ax.plot(months, series, marker="o", label=sys_id)
    ax.set_ylim(60, 100)
    ax.set_ylabel("STIG-style compliance %")
    ax.set_title("STIG-style configuration compliance trend (synthetic)")
    ax.legend(loc="lower left", ncol=2, fontsize=8)
    ax.grid(True, linestyle=":", alpha=0.6)
    fig.autofmt_xdate()
    return save(fig, "compliance_trend.png")


def chart_account_review(rows: list[dict]) -> tuple[Path, dict]:
    counts: dict[str, int] = defaultdict(int)
    by_type: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for row in rows:
        counts[row["review_status"]] += 1
        by_type[row["account_type"]][row["review_status"]] += 1
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    statuses = ["Reviewed", "Overdue", "Orphaned"]
    colors = {"Reviewed": "#548235", "Overdue": "#C45911", "Orphaned": "#C00000"}
    values = [counts.get(s, 0) for s in statuses]
    ax.bar(statuses, values, color=[colors[s] for s in statuses])
    ax.set_ylabel("Accounts")
    ax.set_title("Account review status (synthetic)")
    for i, v in enumerate(values):
        ax.text(i, v + 0.15, str(v), ha="center")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    return save(fig, "account_review_status.png"), {"counts": dict(counts), "by_type": {k: dict(v) for k, v in by_type.items()}}


def chart_training(rows: list[dict]) -> tuple[Path, list[dict]]:
    trainings = sorted({r["training_name"] for r in rows})
    depts = sorted({r["department"] for r in rows})
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    x = range(len(depts))
    width = 0.25
    palette = ["#1F4E79", "#5B9BD5", "#C45911"]
    for i, training in enumerate(trainings):
        vals = []
        for dept in depts:
            match = next(r for r in rows if r["department"] == dept and r["training_name"] == training)
            vals.append(float(match["completion_pct"]))
        offset = (i - (len(trainings) - 1) / 2) * width
        ax.bar([xi + offset for xi in x], vals, width, label=training, color=palette[i])
    ax.set_xticks(list(x))
    ax.set_xticklabels(depts, rotation=15, ha="right")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Completion %")
    ax.set_title("Security training completion by department (synthetic)")
    ax.axhline(90, color="#C00000", linestyle="--", linewidth=1, label="90% target")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    return save(fig, "training_completion.png"), rows


def write_summary(compliance_meta: dict, account_meta: dict, training_rows: list[dict], paths: list[Path]) -> Path:
    latest = compliance_meta["rows"]
    jump = next(r for r in latest if r["system_id"] == "ARP-JUMP")
    lags = [r for r in latest if float(r["stig_style_compliance_pct"]) < 90]
    overdue = account_meta["counts"].get("Overdue", 0)
    orphaned = account_meta["counts"].get("Orphaned", 0)
    training_lags = [r for r in training_rows if float(r["completion_pct"]) < 90]
    lines = [
        "# Monthly continuous monitoring summary (synthetic)",
        "",
        f"**As of:** {AS_OF.isoformat()}",
        "**Organization:** Acme Civic Services (fictional)",
        "**System context:** Acme Records Portal sample estate",
        "",
        "This summary is generated from synthetic CSVs. It is not an operational report.",
        "",
        "## Highlights",
        "",
        f"- Latest compliance month: **{compliance_meta['latest_month']}**.",
        f"- Systems below the 90% STIG-style baseline: **{len(lags)}**"
        + (f" ({', '.join(r['system_id'] + ' ' + r['stig_style_compliance_pct'] + '%' for r in lags)})." if lags else "."),
        f"- Jump host residual findings (sample): patch {jump['patch_compliance_pct']}%, STIG-style {jump['stig_style_compliance_pct']}%, open critical {jump['critical_vulns_open']}, open high {jump['high_vulns_open']}.",
        f"- Account review: **{orphaned}** orphaned, **{overdue}** overdue, {account_meta['counts'].get('Reviewed', 0)} reviewed.",
        f"- Training items under 90% completion: **{len(training_lags)}**"
        + (": " + "; ".join(f"{r['department']} / {r['training_name']} ({r['completion_pct']}%)" for r in training_lags) + "." if training_lags else "."),
        "",
        "## Recommended discussion points (sample)",
        "",
        "1. Treat ARP-JUMP configuration compliance as the priority system issue, consistent with the sample POA&M items on STIG-style scanning and integrity monitoring.",
        "2. Disable or recertify orphaned accounts before the next monthly package.",
        "3. Follow up with Records Operations on phishing practicum completion.",
        "",
        "## Charts",
        "",
    ]
    for path in paths:
        lines.append(f"- `{path.name}`")
    lines.extend(["", "Views my own.", ""])
    output = OUTPUT / "monthly_summary.md"
    output.write_text("\n".join(lines), encoding="utf-8")
    return output


def main() -> None:
    compliance = read_csv(DATA / "patch_stig_compliance.csv")
    accounts = read_csv(DATA / "account_review.csv")
    training = read_csv(DATA / "training_completion.csv")

    c_path, c_meta = chart_compliance_by_system(compliance)
    t_path = chart_compliance_trend(compliance)
    a_path, a_meta = chart_account_review(accounts)
    tr_path, tr_rows = chart_training(training)
    summary = write_summary(c_meta, a_meta, tr_rows, [c_path, t_path, a_path, tr_path])
    print(f"Wrote charts and summary under {OUTPUT}")
    print(f"  {c_path.name}, {t_path.name}, {a_path.name}, {tr_path.name}, {summary.name}")


if __name__ == "__main__":
    main()
