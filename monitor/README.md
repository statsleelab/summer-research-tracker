# Source monitoring

The tracker stores fingerprints of official program pages in `source_state.json`.

`scripts/check_updates.py` checks the current pages and writes `latest_report.md` when a source changes. The scheduled workflow opens a pull request for review instead of directly changing program facts.

Schedule:
- October 1
- January 2
- manual run from the Actions tab

The first successful run establishes baselines.
