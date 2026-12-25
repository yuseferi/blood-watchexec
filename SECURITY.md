# Security

Please report security problems privately, through [GitHub's private reporting form](https://github.com/yuseferi/blood-watchexec/security/advisories/new), not in a public issue. Only the latest version on `main` gets fixes.

## Known limits

- `blood-watchexec` runs the command you give it, with your permissions, each time a file changes. Do not watch a folder that others can write to with a command that runs its contents.
- The command runs through `sh -c`, like in watchexec, so the shell reads characters such as `;` and `$`. File names are never put into it. With `-n` the program runs directly, without a shell.

## Why it needs this access

- **Processes:** it starts your command, and runs `kill` to ask it and the processes it started to stop.
- **Native code:** this repository has no C code. Blood's own `watch` and `walk` packages call the operating system to watch and list folders, which is why `package.blood` has `ffi` and `allow_ffi`.
- **Files:** it reads folder contents and ignore files. It does not write files or use the network.
