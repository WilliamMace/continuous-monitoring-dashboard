# Power BI Build Guide — Acme Continuous Monitoring Sample

This guide walks through building a small Power BI Desktop report from the synthetic CSVs in `data/`. It uses only those files. It does not connect to any live system, SIEM, or organizational tenant.

The Python matplotlib report in this repository already produces a monthly pack. Use Power BI when you want interactive filters or a shareable `.pbix` in your own environment.

**These steps have not been executed in this repository** (no `.pbix` is included). Follow them on a workstation where Power BI Desktop is installed.

## 1. Prerequisites

- Power BI Desktop (current version)
- The three CSV files, after running `python src/generate_data.py` or using the committed samples:
  - `data/patch_stig_compliance.csv`
  - `data/account_review.csv`
  - `data/training_completion.csv`

## 2. Load the data

1. Open Power BI Desktop and choose **Get data** → **Text/CSV**.
2. Load `patch_stig_compliance.csv`. In the Power Query preview, confirm:
   - `month` is a date (first of each month)
   - `patch_compliance_pct` and `stig_style_compliance_pct` are decimal numbers
   - `hosts_in_scope`, `critical_vulns_open`, and `high_vulns_open` are whole numbers
3. Repeat for `account_review.csv`:
   - `last_login`, `last_review_date`, `next_review_due`, and `as_of` are dates
4. Repeat for `training_completion.csv`:
   - `assigned` and `completed` are whole numbers
   - `completion_pct` is decimal
   - `cycle_end` and `as_of` are dates
5. Close and apply.

Give the queries clear names: `Compliance`, `AccountReview`, and `Training`.

## 3. Optional model cleanup

- You do not need relationships among the three tables for the starter visuals; each visual can use a single table. If you later add a date table, relate `Compliance[month]` and the review/training `as_of` fields to it.
- Hide columns you will not plot, if you prefer a cleaner field list.
- Add a report-level text box: “Synthetic data — Acme Civic Services sample. Not operational.”

## 4. Suggested measures

Create these measures on the appropriate table (Power BI formula view):

```dax
Avg Patch Compliance =
AVERAGE(Compliance[patch_compliance_pct])

Avg STIG-style Compliance =
AVERAGE(Compliance[stig_style_compliance_pct])

Open Critical Vulns =
SUM(Compliance[critical_vulns_open])

Overdue Accounts =
CALCULATE(
    COUNTA(AccountReview[account_id]),
    AccountReview[review_status] = "Overdue"
)

Orphaned Accounts =
CALCULATE(
    COUNTA(AccountReview[account_id]),
    AccountReview[review_status] = "Orphaned"
)

Training Completion % =
DIVIDE(SUM(Training[completed]), SUM(Training[assigned]))
```

`Training Completion %` should be formatted as a percentage. The CSV already has a pre-computed `completion_pct` if you prefer to average that column instead; the `DIVIDE` form is better when filters span departments with different assigned counts.

## 5. Suggested page layout (one page is enough)

| Visual | Fields | Notes |
| --- | --- | --- |
| Card | `Avg Patch Compliance` | Filter to the latest month with a slicer or a relative date filter |
| Card | `Avg STIG-style Compliance` | Same month filter |
| Card | `Overdue Accounts` + `Orphaned Accounts` | As-of the snapshot date in the file |
| Clustered bar | `system_id` vs. `patch_compliance_pct` and `stig_style_compliance_pct` | Latest month only; add a 90% constant line if available in your version |
| Line chart | `month` on axis, `stig_style_compliance_pct` on values, legend `system_id` | Trend |
| Stacked bar or donut | `review_status` vs. count of `account_id` | Account review |
| Clustered bar | `department` vs. `completion_pct`, legend `training_name` | Training |
| Slicers | `month`, `system_id`, `department`, `account_type` | Keep them at the top of the page |

Use a simple, readable theme (high contrast, limited colors). This is a management report, not a marketing dashboard.

## 6. Filters to document

- Default the compliance visuals to the latest month in the dataset (December 2026 in the committed sample).
- Provide a “Privileged only” view of account review using `account_type`.
- Do not hide orphaned accounts; they are an intended talking point.

## 7. Publishing and sensitivity

If you publish to Power BI Service, use a personal or training workspace. Do not replace these CSVs with operational data from an employer or government system, and do not publish CUI or live account identifiers. This sample is intended to stay public and synthetic.

## 8. Optional next steps

- Add a fourth CSV for POA&M aging (the schema in `rmf-ato-sample-package/docs/poam.csv` is compatible with a simple table visual).
- Schedule a monthly refresh if you later automate CSV generation on your own machine (not included here).

Views my own.
