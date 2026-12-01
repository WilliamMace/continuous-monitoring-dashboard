# Continuous Monitoring Dashboard (Synthetic)

This repository shows a simple **continuous monitoring metrics** workflow for a fictional organization, Acme Civic Services, and its fictional application, the Acme Records Portal.

It produces:

- Synthetic CSV datasets for patch / STIG-style configuration compliance, account reviews, and security training completion
- A Python report (matplotlib) that writes PNG charts and a short Markdown summary
- A Power BI build guide that uses the same CSVs

All data is **generated**. It is not operational data from any employer, customer, or government system.

## Why this exists

ISSO and GRC roles are often asked to report a short set of repeatable metrics (see the sample continuous monitoring plan in the companion `rmf-ato-sample-package` repository). This project demonstrates how I would structure the data, generate a reviewable monthly pack, and document a Power BI path for the same measures — without claiming a production SIEM or a live agency dashboard.

## Metrics in this sample

| Dataset | File | What it represents |
| --- | --- | --- |
| Patch and STIG-style compliance | `data/patch_stig_compliance.csv` | Monthly compliance percentages for fictional systems against patch currency and a STIG-style configuration baseline |
| Account review | `data/account_review.csv` | Privileged and standard accounts, last review date, review status, and orphaned or overdue flags |
| Training completion | `data/training_completion.csv` | Security awareness, phishing, and role-based training completion by fictional department |

STIG-style here means a published secure-configuration checklist used as a scoring baseline in this sample. It is not a scan extract from a real enclave, and it does not include any real host names from an operational environment.

## Repository structure

```
continuous-monitoring-dashboard/
├── README.md
├── LICENSE
├── requirements.txt
├── src/
│   ├── generate_data.py      # writes the three CSVs
│   └── generate_report.py    # reads CSVs, writes PNG charts and a summary
├── data/                     # generated sample CSVs (committed)
├── output/                   # generated charts and markdown summary (committed)
└── docs/
    └── power-bi-build-guide.md
```

## How to run

Use Python 3.11+ (3.13 was used for the sample output in this draft).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/generate_data.py
python src/generate_report.py
```

Outputs:

- `data/*.csv`
- `output/compliance_by_system.png`
- `output/compliance_trend.png`
- `output/account_review_status.png`
- `output/training_completion.png`
- `output/monthly_summary.md`

The generator uses a fixed random seed so the committed sample is reproducible.

## Power BI

A step-by-step guide to load the same CSVs into Power BI Desktop is in [`docs/power-bi-build-guide.md`](docs/power-bi-build-guide.md). This repository does not include a `.pbix` file (those are binary and often environment-specific).

## What this is not

- Not a real continuous monitoring program or authority-to-operate evidence pack
- Not Streamlit, not a hosted dashboard, and not connected to any cloud account
- Not a substitute for a SIEM, GRC platform, or official agency reporting template

## License

MIT License.

Views my own.
