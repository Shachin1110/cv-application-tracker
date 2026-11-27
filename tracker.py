#!/usr/bin/env python3
"""A small, dependency-free command-line tracker for job and internship applications."""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("applications.db")
STATUSES = ("saved", "applied", "interview", "offer", "rejected", "withdrawn")


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'saved',
        applied_on TEXT,
        deadline TEXT,
        url TEXT,
        contact TEXT,
        notes TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL
    )""")
    return db


def valid_date(value: str | None) -> str | None:
    if value is None or value == "":
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use YYYY-MM-DD for dates.") from exc


def add(args: argparse.Namespace) -> None:
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO applications(company, role, status, applied_on, deadline, url, contact, notes, created_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (args.company, args.role, args.status, args.applied_on, args.deadline, args.url, args.contact, args.notes, datetime.now().isoformat(timespec="seconds")),
        )
    print(f"Added application #{cursor.lastrowid}: {args.role} at {args.company}")


def list_apps(args: argparse.Namespace) -> None:
    query = "SELECT * FROM applications"
    params: tuple[str, ...] = ()
    if args.status:
        query += " WHERE status = ?"
        params = (args.status,)
    query += " ORDER BY COALESCE(deadline, '9999-12-31'), company COLLATE NOCASE"
    with connect() as db:
        rows = db.execute(query, params).fetchall()
    if not rows:
        print("No applications found. Add one with: python tracker.py add")
        return
    print(f"{'ID':<4} {'STATUS':<11} {'COMPANY':<22} {'ROLE':<28} {'DEADLINE':<12} APPLIED")
    print("-" * 92)
    for row in rows:
        print(f"{row['id']:<4} {row['status']:<11} {row['company'][:21]:<22} {row['role'][:27]:<28} {(row['deadline'] or '-'):<12} {row['applied_on'] or '-'}")


def update(args: argparse.Namespace) -> None:
    with connect() as db:
        cur = db.execute("UPDATE applications SET status = ? WHERE id = ?", (args.status, args.id))
    if cur.rowcount == 0:
        print(f"No application with ID {args.id}.", file=sys.stderr)
        raise SystemExit(1)
    print(f"Updated application #{args.id} to {args.status}.")


def delete(args: argparse.Namespace) -> None:
    with connect() as db:
        cur = db.execute("DELETE FROM applications WHERE id = ?", (args.id,))
    if cur.rowcount == 0:
        print(f"No application with ID {args.id}.", file=sys.stderr)
        raise SystemExit(1)
    print(f"Deleted application #{args.id}.")


def stats(_: argparse.Namespace) -> None:
    with connect() as db:
        rows = db.execute("SELECT status, COUNT(*) AS total FROM applications GROUP BY status").fetchall()
        total = db.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    counts = {row["status"]: row["total"] for row in rows}
    print(f"Applications tracked: {total}")
    for status in STATUSES:
        print(f"  {status.title():<11} {counts.get(status, 0)}")


def export(args: argparse.Namespace) -> None:
    with connect() as db:
        rows = db.execute("SELECT id, company, role, status, applied_on, deadline, url, contact, notes, created_at FROM applications ORDER BY id").fetchall()
    with open(args.file, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "company", "role", "status", "applied_on", "deadline", "url", "contact", "notes", "created_at"])
        writer.writerows([tuple(row) for row in rows])
    print(f"Exported {len(rows)} application(s) to {args.file}.")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="Track job and internship applications from your terminal.")
    sub = root.add_subparsers(dest="command", required=True)
    p = sub.add_parser("add", help="Add a company and role")
    p.add_argument("company", help="Company or organization")
    p.add_argument("role", help="Role title")
    p.add_argument("--status", choices=STATUSES, default="saved")
    p.add_argument("--applied-on", type=valid_date, help="Application date (YYYY-MM-DD)")
    p.add_argument("--deadline", type=valid_date, help="Application deadline (YYYY-MM-DD)")
    p.add_argument("--url", help="Job listing URL")
    p.add_argument("--contact", help="Recruiter or contact name")
    p.add_argument("--notes", default="", help="Follow-up notes")
    p.set_defaults(func=add)
    p = sub.add_parser("list", help="List tracked applications")
    p.add_argument("--status", choices=STATUSES, help="Filter by status")
    p.set_defaults(func=list_apps)
    p = sub.add_parser("update", help="Change an application's status")
    p.add_argument("id", type=int)
    p.add_argument("status", choices=STATUSES)
    p.set_defaults(func=update)
    p = sub.add_parser("delete", help="Remove an application")
    p.add_argument("id", type=int)
    p.set_defaults(func=delete)
    p = sub.add_parser("stats", help="Show counts by status")
    p.set_defaults(func=stats)
    p = sub.add_parser("export", help="Export applications to CSV")
    p.add_argument("file", nargs="?", default="applications.csv")
    p.set_defaults(func=export)
    return root


if __name__ == "__main__":
    arguments = parser().parse_args()
    arguments.func(arguments)
