# ApplyTrack — CV & Application Tracker

A simple Python command-line project for keeping job and internship applications organized. It stores records in a local SQLite database, so there are no packages to install and your tracker data stays on your computer.

## Features

- Record a company, role, status, dates, listing link, contact and notes
- View all applications or filter by status
- Update a status as you move through the process
- See a count of applications in each status
- Export your records to CSV

## Requirements

- Python 3.10 or newer
- No third-party packages

## Getting started

Open a terminal in this folder and run:

```bash
python tracker.py --help
python tracker.py add "Northstar Labs" "Junior Python Developer" --deadline 2026-12-15 --url https://example.com/jobs/123 --notes "Tailor CV to mention the portfolio project"
python tracker.py list
```

On some systems, use `python3` instead of `python`.

## Commands

```text
python tracker.py add COMPANY ROLE [--status STATUS] [--applied-on YYYY-MM-DD] [--deadline YYYY-MM-DD] [--url URL] [--contact NAME] [--notes TEXT]
python tracker.py list [--status STATUS]
python tracker.py update ID STATUS
python tracker.py stats
python tracker.py export [FILE.csv]
python tracker.py delete ID
```

Statuses: `saved`, `applied`, `interview`, `offer`, `rejected`, `withdrawn`.

## Data and privacy

The app creates `applications.db` beside `tracker.py` the first time it runs. That database is ignored by Git so company names, contacts, and private notes will not be uploaded with the source code. Back it up yourself if you want to keep the data.

## Project structure

```text
cv-application-tracker/
├── .gitignore
├── LICENSE
├── README.md
└── tracker.py
```

## Repository

This project is published at [github.com/Shachin1110/cv-application-tracker](https://github.com/Shachin1110/cv-application-tracker). To publish your own changes from this folder, run:

   ```bash
   git init
   git add README.md tracker.py .gitignore LICENSE
   git commit -m "Build CV application tracker"
   git branch -M main
   git remote add origin https://github.com/Shachin1110/cv-application-tracker.git
   git push -u origin main
   ```

GitHub may open a sign-in prompt during `git push`.
