# Running Plain jobs in production (runbook)

## Before the first run
1. `plain job.plain --check` then `--test`, then a real run on a copy of the data. Keep `job.log`.
2. Secrets: environment variables or `--env-file` (never in the program, never in Git).
3. Put `alert secret("ALERT_URL")` near the top and add `--ping` to a heartbeat monitor.
4. Choose the safest mode that still works: `--sandbox` (files only in the job's folder), `--offline` (no web), `--read-only` (no saving), `--memory 2000`, `--timeout 900`.

## Scheduling
- Linux/Mac cron, daily 07:00: `0 7 * * * cd /jobs/sales && plain job.plain --sandbox --timeout 900 --ping https://hc-ping.com/ID`
- Windows Task Scheduler: action `plain job.plain --timeout 900`, start in the job's folder, run whether the user is logged on or not.
- Only one copy of a job runs at a time (`job.lock`). A second copy exits with code 3, which is normal, not an error.

## What to watch
| Signal | Meaning | Action |
|---|---|---|
| Alert message | The job failed. It names the line and the reason | Fix the cause, run again |
| Heartbeat missing | The job did not run or did not finish | Check the scheduler, the lock file and the log |
| Exit code 1 | Job failed | Read `job.log` |
| Exit code 3 | Skipped, previous run still going | Normal unless it repeats for hours |
| "values could not be read" in the log | Some dates or numbers were unreadable | Look at the rows; they were blanked, not guessed |
| "removed along the way" in the log | Rows were removed by `keep` or `unique` | `save removed to "removed.csv"` to review them |

Logs: `job.log` (text, or JSON with `PLAIN_LOG_FORMAT=json`), rotated at 1 MB. State for incremental jobs: `job.state.json`.

## AI jobs
- Start with `--test` (nothing is sent), then `--ai-limit 5`, then the real run. Calls cost money: watch the log line "AI: N call(s) made ... characters sent to host".
- Keep `job.ai-cache.json` (it makes re-runs free and repeatable); delete it to force fresh answers.
- Measure accuracy on a labeled sample before trusting results, send blanks and low-confidence rows to a person, and re-measure after changing the model or instructions.

## Troubleshooting
| Symptom | Likely cause |
|---|---|
| "has no value yet" | A name was used before `set`, or a column name is misspelled (columns are lowercase with `_`) |
| "I need true or false here" | Use a comparison: `if age > 17` |
| "needs numbers, but found ..." | A number column has text; clean it with `number(x, 0)` |
| "cannot be solved" | Two columns repeat each other (drop one) |
| "The job may only use files inside its own folder" | `--sandbox` is on; move the file into the job's folder |
| "Web access is turned off" | `--offline` is on |
| Anything starting "Something unexpected" | A bug: rerun with `--debug` and report it (see `SECURITY.md` / issue template) |

## Backups and upgrades
- Back up the program, its data files and `job.state.json`. Output files are written complete before replacing the old ones, so a crash never leaves half a file (a stray `.tmp` file may remain and is overwritten next run).
- Upgrade by replacing `plain.py` (or `pip install -U .`). Programs written for 1.x keep working. Read `CHANGELOG.md` first: a few results changed on purpose (for example `round` follows Excel).
- Test an upgrade with `plain job.plain --test` on a copy before the scheduled run.


## Privacy, records and regulatory review

For any job that processes personal, confidential or regulated information, the operating organisation should record:
- The purpose and lawful basis for processing, where applicable.
- The data categories, source, access permissions and retention period.
- Whether data is sent to an AI provider or another external endpoint, and the provider's contractual and transfer arrangements.
- The Plain version, program version, model/provider configuration and material changes.
- The validation method, human-review responsibility and incident/escalation route.

Do not assume that `--ai-redact`, `--sandbox`, `--offline` or `--read-only` alone establishes legal compliance or anonymises data. Review [SECURITY.md](SECURITY.md), [AI_ENGINEERING.md](AI_ENGINEERING.md) and [REGULATORY_READINESS.md](REGULATORY_READINESS.md).

Review the regulatory-readiness record at least quarterly and before a material release, new AI provider, new data flow, hosted-service launch or entry into a new jurisdiction. Check the current law and regulator guidance rather than relying solely on a previous review date.
