#!/usr/bin/env python3
"""Generate synthetic continuous-monitoring CSVs for the Acme Records Portal sample."""

from __future__ import annotations

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

SEED = 20261201
AS_OF = date(2026, 12, 1)

SYSTEMS = [
    ("ARP-APP", "Acme Records Portal application"),
    ("ARP-DB", "ARP database cluster"),
    ("ARP-JUMP", "Operations jump host"),
    ("ARP-CI", "Build and deploy runners"),
    ("ACME-IDP", "Workforce identity connector (interface only)"),
]

DEPARTMENTS = [
    "Digital Services",
    "Records Operations",
    "Security",
    "Platform Engineering",
    "Privacy",
]

TRAININGS = [
    "Security awareness",
    "Phishing practicum",
    "Role-based (privileged user)",
]

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def month_starts(n: int = 6, end: date = AS_OF) -> list[date]:
    """Return the first day of the last n months, ending at the month of `end`."""
    months: list[date] = []
    year, month = end.year, end.month
    for _ in range(n):
        months.append(date(year, month, 1))
        month -= 1
        if month == 0:
            year -= 1
            month = 12
    return list(reversed(months))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_compliance(rng: random.Random) -> list[dict]:
    rows: list[dict] = []
    # Start points and slight upward trend with one lagging system (jump host).
    base = {
        "ARP-APP": (92.0, 88.0),
        "ARP-DB": (95.0, 91.0),
        "ARP-JUMP": (78.0, 71.0),
        "ARP-CI": (90.0, 86.0),
        "ACME-IDP": (97.0, 94.0),
    }
    for i, month in enumerate(month_starts()):
        for sys_id, sys_name in SYSTEMS:
            patch0, stig0 = base[sys_id]
            patch = min(99.5, patch0 + i * 0.8 + rng.uniform(-1.2, 1.2))
            stig = min(99.0, stig0 + i * 1.0 + rng.uniform(-1.5, 1.5))
            if sys_id == "ARP-JUMP" and month.month == 11:
                stig -= 4.0  # visible dip to discuss in the sample summary
            rows.append(
                {
                    "month": month.isoformat(),
                    "system_id": sys_id,
                    "system_name": sys_name,
                    "environment": "synthetic-lab",
                    "patch_compliance_pct": f"{max(0.0, patch):.1f}",
                    "stig_style_compliance_pct": f"{max(0.0, stig):.1f}",
                    "hosts_in_scope": str(rng.randint(2, 12) if sys_id != "ARP-DB" else rng.randint(2, 4)),
                    "critical_vulns_open": str(max(0, rng.randint(-1, 2) + (2 if sys_id == "ARP-JUMP" else 0))),
                    "high_vulns_open": str(max(0, rng.randint(0, 4) + (3 if sys_id == "ARP-JUMP" else 0))),
                }
            )
    return rows


def generate_accounts(rng: random.Random) -> list[dict]:
    rows: list[dict] = []
    # Fictional, clearly synthetic usernames. No real people.
    names = [
        ("jhale.admin", "Privileged", "Digital Services"),
        ("pshah.sec", "Privileged", "Security"),
        ("cnguyen.ops", "Privileged", "Platform Engineering"),
        ("arivera.issm", "Privileged", "Security"),
        ("breakglass.emer", "Privileged", "Security"),
        ("rclerk01", "Standard", "Records Operations"),
        ("rclerk02", "Standard", "Records Operations"),
        ("rclerk03", "Standard", "Records Operations"),
        ("rsupv01", "Standard", "Records Operations"),
        ("dserv01", "Standard", "Digital Services"),
        ("dserv02", "Standard", "Digital Services"),
        ("plat01", "Standard", "Platform Engineering"),
        ("plat02", "Standard", "Platform Engineering"),
        ("priv01", "Standard", "Privacy"),
        ("svc.arp.ci", "Service", "Platform Engineering"),
        ("svc.arp.scan", "Service", "Security"),
        ("former.contractor", "Standard", "Digital Services"),
        ("rclerk.departed", "Standard", "Records Operations"),
    ]
    for account_id, account_type, dept in names:
        if account_id in {"former.contractor", "rclerk.departed"}:
            status = "Orphaned"
            last_review = AS_OF - timedelta(days=rng.randint(100, 200))
            last_login = last_review - timedelta(days=rng.randint(20, 60))
            due = last_review + timedelta(days=90)
        elif account_id == "breakglass.emer":
            status = "Reviewed"
            last_review = AS_OF - timedelta(days=rng.randint(5, 20))
            last_login = date(2026, 3, 4)  # rare use, fictional
            due = last_review + timedelta(days=30)
        elif account_type == "Privileged":
            last_review = AS_OF - timedelta(days=rng.randint(10, 50))
            due = last_review + timedelta(days=30)
            status = "Overdue" if due < AS_OF else "Reviewed"
            last_login = AS_OF - timedelta(days=rng.randint(0, 14))
        elif account_type == "Service":
            last_review = AS_OF - timedelta(days=rng.randint(20, 80))
            due = last_review + timedelta(days=90)
            status = "Overdue" if due < AS_OF else "Reviewed"
            last_login = AS_OF - timedelta(days=rng.randint(0, 2))
        else:
            last_review = AS_OF - timedelta(days=rng.randint(15, 100))
            due = last_review + timedelta(days=90)
            status = "Overdue" if due < AS_OF else "Reviewed"
            last_login = AS_OF - timedelta(days=rng.randint(0, 21))
        rows.append(
            {
                "account_id": account_id,
                "account_type": account_type,
                "department": dept,
                "system_id": "ARP-APP" if account_type != "Service" else "ARP-CI",
                "last_login": last_login.isoformat(),
                "last_review_date": last_review.isoformat(),
                "next_review_due": due.isoformat(),
                "review_status": status,
                "as_of": AS_OF.isoformat(),
            }
        )
    return rows


def generate_training(rng: random.Random) -> list[dict]:
    rows: list[dict] = []
    # Headcount by department (synthetic)
    headcount = {
        "Digital Services": 8,
        "Records Operations": 14,
        "Security": 4,
        "Platform Engineering": 6,
        "Privacy": 2,
    }
    completion_base = {
        "Security awareness": 0.96,
        "Phishing practicum": 0.91,
        "Role-based (privileged user)": 0.88,
    }
    # Privileged-user training is only assigned to Security, Platform, Digital Services leads
    assigned_ratio = {
        "Security awareness": 1.0,
        "Phishing practicum": 1.0,
        "Role-based (privileged user)": {
            "Digital Services": 0.4,
            "Records Operations": 0.15,
            "Security": 1.0,
            "Platform Engineering": 0.7,
            "Privacy": 0.5,
        },
    }
    cycle_end = date(2026, 12, 31)
    for dept, n in headcount.items():
        for training in TRAININGS:
            ratio = assigned_ratio[training]
            assigned = int(round(n * (ratio if isinstance(ratio, float) else ratio[dept])))
            assigned = max(assigned, 1 if training != "Role-based (privileged user)" else assigned)
            rate = completion_base[training] + rng.uniform(-0.08, 0.04)
            if dept == "Records Operations" and training == "Phishing practicum":
                rate -= 0.12  # visible lag
            rate = min(max(rate, 0.55), 1.0)
            completed = int(round(assigned * rate))
            completed = min(completed, assigned)
            rows.append(
                {
                    "department": dept,
                    "training_name": training,
                    "cycle": "CY2026",
                    "cycle_end": cycle_end.isoformat(),
                    "assigned": str(assigned),
                    "completed": str(completed),
                    "completion_pct": f"{(completed / assigned * 100) if assigned else 0:.1f}",
                    "as_of": AS_OF.isoformat(),
                }
            )
    return rows


def main() -> None:
    rng = random.Random(SEED)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(
        DATA_DIR / "patch_stig_compliance.csv",
        [
            "month",
            "system_id",
            "system_name",
            "environment",
            "patch_compliance_pct",
            "stig_style_compliance_pct",
            "hosts_in_scope",
            "critical_vulns_open",
            "high_vulns_open",
        ],
        generate_compliance(rng),
    )
    write_csv(
        DATA_DIR / "account_review.csv",
        [
            "account_id",
            "account_type",
            "department",
            "system_id",
            "last_login",
            "last_review_date",
            "next_review_due",
            "review_status",
            "as_of",
        ],
        generate_accounts(rng),
    )
    write_csv(
        DATA_DIR / "training_completion.csv",
        [
            "department",
            "training_name",
            "cycle",
            "cycle_end",
            "assigned",
            "completed",
            "completion_pct",
            "as_of",
        ],
        generate_training(rng),
    )
    print(f"Wrote CSVs to {DATA_DIR}")


if __name__ == "__main__":
    main()
