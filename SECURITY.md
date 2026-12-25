# Security

Please report security problems privately, through [GitHub's private reporting form](https://github.com/yuseferi/blood-watchexec/security/advisories/new), not in a public issue. Only the latest version on `main` gets fixes.

## Known limits

- `blood-watchexec` runs the command you give it, with your permissions, each time a file changes. Do not watch a folder that others can write to with a command that runs its contents.
