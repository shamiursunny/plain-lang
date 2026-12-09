# Security

## Reporting a vulnerability

Please do not report security vulnerabilities in a public issue.

1. Open the repository's **Security** tab and use **Report a vulnerability** if private vulnerability reporting is enabled.
2. If that option is unavailable, contact the maintainer privately through the [maintainer's GitHub profile](https://github.com/shamiursunny) and request a private channel for disclosure.

Include the Plain version (`plain --version`), the affected environment, the impact, and a small reproducible example where safe. Do not include real credentials, private customer data, or other secrets in the report.

## What Plain protects, and what it does not

A Plain program is code. **Only run programs you trust**, the same as any script.

Built in:
- No telemetry and no AI service. Data leaves your computer only through `load` from a web address, `fetch`, `post`, `send` and `alert`.
- Keys in web addresses (`?key=...`) and passwords in addresses are hidden from messages, logs and alerts.
- A key sent with `with "..." ` is not sent to another site after a redirect.
- Downloads over 100 MB and text files over 50 MB are refused. Excel files with unsafe XML are refused.
- SQLite files are opened read-only when loading. `sql()` cannot attach other database files.
- Text that starts with `=` or `@` is defused in CSV files so Excel cannot run it as a formula.
- Files are written completely before they replace the old one. One run per job at a time.

Safe modes for programs you did not write or fully trust: `--sandbox --offline --read-only --memory 2000 --timeout 900`. With these a program can only read files in its own folder, cannot reach the network, cannot save anything and cannot use unlimited memory or time. Logs and the lock file are still written. Safe modes reduce risk; they are not a replacement for running untrusted code in a container or virtual machine (a `Dockerfile` is included).

AI features (optional): when you set `PLAIN_AI_PROVIDER`, text from your data is sent to that provider. Use `--ai-redact`, `redact()`, a `local` model, or `--offline` / `--ai-limit 0` when that is not acceptable. Public free AI services log what you send: use made-up data there. Model answers are untrusted text: Plain validates them and never runs them as code, but you must not use free-text answers as file names, SQL or commands. Text in your data can try to give the model instructions (prompt injection); the validated functions resist this, free-text `ask_model` does not. Keys are kept out of logs, messages and redirects.

Your responsibility:
- Keep secrets in environment variables or an `--env-file` that is **not** in version control. Never write them in a program.
- Limit what the account running the job can read and write.
- A model file (`model.json`) holds training data for nearest-neighbour models. Treat it like the data.

## Supported versions

Security fixes go into the latest 1.x release.
