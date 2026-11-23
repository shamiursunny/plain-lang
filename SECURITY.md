# Security

## Reporting a problem
Email the maintainer privately (put your address here before publishing) instead of opening a public issue. Include the Plain version (`plain --version`) and a small program that shows the problem.

## What Plain protects, and what it does not
A Plain program is code. **Only run programs you trust**, the same as any script.

Built in:
- No telemetry and no AI service. Data leaves your computer only through `load` from a web address, `fetch`, `post`, `send` and `alert`.
- Keys in web addresses (`?key=...`) and passwords in addresses are hidden from messages, logs and alerts.
- A key sent with `with "..."` is not sent to another site after a redirect.
- Downloads over 100 MB and text files over 50 MB are refused. Excel files with unsafe XML are refused.
- SQLite files are opened read-only when loading. `sql()` cannot attach other database files.
- Text that starts with `=` or `@` is defused in CSV files so Excel cannot run it as a formula.
- Files are written completely before they replace the old one. One run per job at a time.

Your responsibility:
- Keep secrets in environment variables or an `--env-file` that is **not** in version control. Never write them in a program.
- Limit what the account running the job can read and write.
- A model file (`model.json`) holds training data for nearest-neighbour models. Treat it like the data.

## Supported versions
Security fixes go into the latest 1.x release.
