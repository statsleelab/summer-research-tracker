# Summer Research Tracker

A lightweight, open tracker for U.S. undergraduate and graduate summer research and internship opportunities in statistics, biostatistics, data science, bioinformatics, computational biology, genetics, and biomedical/life-science research.

**Current cycle:** Summer 2027  
**Initial compilation:** December 2, 2026

## What this repository does

- Maintains structured program data in `data/programs.json`
- Publishes a searchable/filterable static website with GitHub Pages
- Monitors official program pages for changes
- Runs automated checks twice during the application cycle
- Opens a pull request when monitored source pages change, so updates can be reviewed before merging

## Planned public site

Once GitHub Pages is enabled with **GitHub Actions** as the source:

https://statsleelab.github.io/summer-research-tracker/

## Repository structure

```text
data/programs.json          Canonical program list
site/                       Static GitHub Pages site
scripts/check_updates.py    Official-page change detector
monitor/                    Stored source fingerprints and change reports
.github/workflows/
  pages.yml                 Build/deploy website
  refresh.yml               Seasonal monitoring + PR creation
```

## Update schedule

The automated monitor is timed to the summer research and internship application cycle rather than running every day:

- **October 1** — major annual refresh
- **January 2** — deadline/status re-check

The workflow can also be run manually from GitHub Actions.

## Update philosophy

Version 1 intentionally does **not** let automation directly overwrite program deadlines or eligibility rules. Instead, it detects meaningful changes on official pages and opens a pull request with a review report. This reduces the chance of publishing incorrect information.

A future version can add AI-assisted extraction for changed pages and discovery of new programs.

## Data fields

Each entry may include institution, program name, audience, degree level, location, research areas, deadline, program dates, funding, housing/travel support, eligibility, external-access status, citizenship requirements, official URL, status, and last verified date.

## Disclaimer

Program details change. Students should always verify current information on the official program website before applying.
