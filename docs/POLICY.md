# Policy files: rules your organisation sets once

A policy file is a small JSON file kept by an administrator. Run `plain job.plain --policy policy.json` (or set `PLAIN_POLICY=/etc/plain/policy.json`). **A policy can only make things stricter.** A program or command-line option cannot switch a policy rule off.

```json
{
  "sandbox": true,
  "offline": false,
  "read_only": false,
  "allow_hosts": ["api.mycompany.com", "*.internal.mycompany.com"],
  "deny_functions": ["send", "alert", "ask_model"],
  "max_ai_calls": 100,
  "force_ai_redact": true,
  "max_memory_mb": 4000,
  "max_timeout_seconds": 3600,
  "max_load_rows": 5000000,
  "audit_log": "/var/log/plain/audit.jsonl",
  "require_audit": true
}
```
| Setting | Meaning |
|---|---|
| `sandbox`, `offline`, `read_only` | Turn the matching safe mode on for every job |
| `allow_hosts` | Web addresses a job may contact (exact names or `*.domain` patterns). Applies to `load` from a web address, `fetch`, `post`, `send`, `alert`, AI calls and `--ping`. Empty or missing means no rule |
| `deny_functions` | Names of functions or statements that are forbidden (`fetch`, `post`, `sql`, `send`, `alert`, `ask_model`, ...) |
| `max_ai_calls` | The most AI calls a run may make (a lower `--ai-limit` still applies) |
| `force_ai_redact` | Always mask personal patterns before text goes to a model |
| `max_memory_mb`, `max_timeout_seconds`, `max_load_rows` | Upper limits. Lower values on the command line still apply |
| `audit_log` | The audit log every job must write. Overrides `--audit-log` |
| `require_audit` | Refuse to run unless an audit log is configured |

Unknown settings stop the job with a message, so typos cannot silently weaken a rule. Policy rules are recorded in the audit log (`policy: true`, blocked actions as `policy_block` events).
**Deploy it safely:** put the file where only administrators can write it, and run jobs under an account that cannot change it. A policy protects against mistakes and ordinary misuse; it is not a replacement for operating-system permissions or a container for untrusted code.
