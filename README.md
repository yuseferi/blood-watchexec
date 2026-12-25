# blood-watchexec

Run a command again whenever files change. A partial port of [watchexec](https://github.com/watchexec/watchexec) to [Blood](https://github.com/anomalyco/blood).

```console
$ blood-watchexec -e blood -- blood test
[Running: blood test]
...
[Command was successful]
```

Save a `.blood` file and the tests run again.

## Build

Needs Blood 0.0.22.

```sh
git clone https://github.com/yuseferi/blood-watchexec && cd blood-watchexec
blood pkg fetch
blood build -o blood-watchexec
```

## Use

```sh
blood-watchexec -r -- node server.js          # restart a server
blood-watchexec -e js,css -c -- npm run build # only for these extensions, on a clear screen
blood-watchexec -w src -w config.toml -- make # only these places
```

| Option | Meaning |
|---|---|
| `-w PATH` | Folder or file to watch (default: here) |
| `-e EXTS` | Only react to these extensions |
| `-f GLOB`, `-i GLOB` | Only react to, or never react to, matching paths |
| `-r` | Restart the command if it is still running |
| `-o MODE` | For changes during a run: `do-nothing` (default), `queue` or `restart` |
| `-p` | Wait for the first change before running |
| `-c`, `-q` | Clear the screen before each run; print no messages |
| `-d MS` | Wait this long for more changes (default 50) |
| `-n` | Run the program directly, not through `sh` |
| `--stop-timeout SECONDS` | Kill a command that has not stopped after this long (default 10) |

Stopping a command also stops the processes it started. It gets `SIGTERM` first.

## Differences from watchexec

`e2e.py` runs the same scenarios against either program. Compared with watchexec 2.9.1 on macOS, three came out differently:

- A command that writes into the watched folder does not set itself off again. To do that, changes in the first 150 ms after a run are dropped, so a save at that exact moment can be missed. This applies to the `do-nothing` mode; with `queue` or `restart` such a command does loop.
- `.gitignore` is used even outside a Git repository.
- Vim's `*.swp` files are ignored.

Not ported: custom signals, per-run timeouts, events passed to the command, filter files, and Windows. Only the `.gitignore` and `.ignore` at the top of each watched folder are read, not nested ones or those of parent folders. The command gets no keyboard input.

## Tests

```sh
blood test
python3 e2e.py ./blood-watchexec
```

Written with AI assistance. MIT licensed. watchexec is by Félix Saparelli and contributors; this is an independent rewrite that shares no code with it.
