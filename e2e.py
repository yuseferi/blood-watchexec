"""Drives a built binary through real file changes. Works on the original watchexec too."""
import os, pathlib, signal, subprocess, sys, tempfile, time

tool = os.path.abspath(sys.argv[1])

class Session:
    def __init__(self, *args, files=(), cmd="echo run >> $LOG"):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name).resolve()
        self.dir, self.log = base / "work", base / "log"
        self.dir.mkdir()
        for name, text in dict(files).items(): self.put(name, text)
        time.sleep(1.2)  # let the system forget that these files are new
        self.log.touch()
        env = dict(os.environ, LOG=str(self.log), DIR=str(self.dir))
        self.p = subprocess.Popen([tool, *args, "--", cmd], cwd=self.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        time.sleep(1.2)
    def put(self, name, text="x"):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    def lines(self): return self.log.read_text().split()
    def expect(self, want, why, within=6):
        end = time.time() + within
        while time.time() < end and len(self.lines()) < want: time.sleep(0.05)
        time.sleep(0.7)  # anything extra would arrive now
        assert len(self.lines()) == want, f"{why}: {self.lines()}, wanted {want}"
    def __enter__(self): return self
    def __exit__(self, *a):
        self.p.send_signal(signal.SIGINT)
        try: self.p.wait(8)
        except subprocess.TimeoutExpired: self.p.kill(); raise
        finally: self.tmp.cleanup()

with Session() as s:
    s.expect(1, "runs at the start")
    s.put("a"); s.expect(2, "runs on a new file")
    s.put("a", "y"); s.expect(3, "runs on an edit")
    (s.dir / "a").rename(s.dir / "b"); s.expect(4, "a rename is one change")
    (s.dir / "b").unlink(); s.expect(5, "runs on a delete")
    s.put("new/deep/c"); s.expect(6, "runs on a file in a new folder")
    for i in range(50): s.put(f"many{i}")
    s.expect(7, "a burst is one run")

with Session("--postpone") as s:
    s.expect(0, "postpone waits"); s.put("a"); s.expect(1, "then runs")

with Session("-e", "js,css") as s:
    s.put("a.txt"); s.expect(1, "other extensions do not count")
    s.put("a.css"); s.expect(2, "listed extensions do")

with Session("-i", "*.log", files={".gitignore": "out/\n"}) as s:
    
    for name in ["a.log", ".git/HEAD", "a.swp", "out/built"]:
        s.put(name); s.expect(1, f"{name} is ignored", within=0.8)
    s.put("a"); s.expect(2, "the rest do")

with Session("-w", "one", files={"one": "", "two": ""}) as s:
    s.put("two"); s.expect(1, "a neighbour does not count")
    s.put("one"); s.expect(2, "the watched file does")

with Session(cmd="echo run >> $LOG; echo x > $DIR/output") as s:
    s.expect(1, "a command's own output does not loop", within=3)

slow = "echo start >> $LOG; sleep 2; echo end >> $LOG"
with Session(cmd=slow) as s:
    s.put("a"); s.expect(2, "changes during a run are dropped")
with Session("-o", "queue", cmd=slow) as s:
    s.put("a"); time.sleep(0.4); s.put("b"); s.expect(4, "queued changes become one run")
    assert s.lines() == ["start", "end"] * 2, s.lines()
with Session("-r", cmd=slow) as s:
    s.put("a"); s.expect(3, "a restart cuts the first run short")
    assert s.lines() == ["start", "start", "end"], s.lines()

with Session("-r", cmd="trap 'echo bye >> $LOG; exit' TERM; echo hi >> $LOG; while :; do sleep 0.1; done") as s:
    s.put("a"); s.expect(3, "the command is asked to stop first")
    assert s.lines() == ["hi", "bye", "hi"], s.lines()

s = Session(cmd="sleep 77 & echo $! >> $LOG; wait")
pid = int(s.lines()[0])
s.p.send_signal(signal.SIGINT); s.p.wait(8)
time.sleep(0.3)
try: os.kill(pid, 0); raise SystemExit("a process the command started was left running")
except ProcessLookupError: pass
s.tmp.cleanup()
print("e2e ok")
