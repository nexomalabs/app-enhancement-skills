#!/usr/bin/env python3
"""Look for keys and passwords in the files and in the whole git history.

  find_secrets.py                        files and history
  find_secrets.py --no-history           only the files as they are now
  find_secrets.py --allow allowed.txt    leave out places you have checked

Prints the place and the kind of secret, never the value. Ignored files, such as a
local .env, are left out. It knows common shapes only: finding nothing proves nothing.
Binary files are judged by their name, and submodules are not searched.

--allow takes a text file with one place per line, as printed (path:line@commit).
Text after " #" is a comment.

Exit: 0 nothing found, 1 something to look at, 2 could not look everywhere.
Only reads the repository. Needs nothing but git and Python 3.9 or newer.
"""
import argparse
import base64
import os
import re
import subprocess
import sys

LOCK = re.compile(r"(^|/)(package-lock\.json|npm-shrinkwrap\.json|[^/]+\.lock|pnpm-lock\.yaml|bun\.lockb|go\.sum|Package\.resolved)$")
FILE = re.compile(r"(^|/)\.env(\.(?!(example|sample|template)$)[^/]+)?$|\.(pem|p8|p12|pfx|jks|keystore)$|(^|/)(id_(rsa|ecdsa|ed25519)|(credentials|service-?account)[^/]*\.json)$", re.I)
EXAMPLE = re.compile(r"(^|/)(tests?|__tests__|specs?|fixtures?|examples?|docs?)/|[._-](test|spec|example|sample|template)(\.|$)|\.(md|mdx|rst)$", re.I)
KINDS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[0-9A-Za-z]{30,}|github_pat_\w{30,})")),
    ("GitLab token", re.compile(r"\bglpat-[\w-]{20,}")),
    ("npm token", re.compile(r"\bnpm_[0-9A-Za-z]{36}\b")),
    ("Slack token or webhook", re.compile(r"\bxox[abeprs]-[0-9A-Za-z-]{10,}|hooks\.slack\.com/services/T\w+/B\w+/\w+")),
    ("payment key", re.compile(r"\b(?:[sr]k_(?:live|test)_[0-9A-Za-z]{16,}|whsec_[0-9A-Za-z+/=]{20,})")),
    ("AI service key", re.compile(r"\bsk-(?=[\w-]*\d)(?=[\w-]*[A-Z])[\w-]{20,}")),
    ("SendGrid key", re.compile(r"\bSG\.[\w-]{16,}\.[\w-]{16,}")),
    ("Google API key (may be public: check its limits)", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
    ("Supabase service key", re.compile(r"\beyJ[\w-]+\.(eyJ[\w-]+)\.[\w-]+")),
    ("password in an address", re.compile(r"\b[a-z][a-z0-9+.-]{1,20}://[^\s:/@\"'<>]{0,80}:([^\s/@\"'<>]{3,200})@[\w.-]")),
    ("password or secret", re.compile(r"(?i)(?:password|passwd|secret|api[_-]?key|private[_-]?key|(?:access|auth|bot|refresh)[_-]?token)\w{0,30}[\"']?\s*(?::|=>?|:=)\s*[\"']([^\"'\s]{8,})[\"']")),
    ("password or secret", re.compile(r"^\s*(?:export\s+|ENV\s+|-\s+)?[A-Z0-9_]*(?:PASSWORD|PASSWD|SECRET|API_?KEY|PRIVATE_KEY|TOKEN)[A-Z0-9_]*\s*[=:]\s*([^\s\"'#(]{8,})\s*(?:#.*)?$")),
]
GENERIC = ("password in an address", "password or secret")
# Not a value, but a place to put one. Used for the two general kinds only.
DUMMY = re.compile(r"(?i)example|your[_-]|changeme|change-me|placeholder|dummy|x{4}|\*{3}|\.{3}|^[<{$%]|\$\{|\{\{|process\.env|^(?:pass(?:word)?|secret|postgres|root|user)$")
# Each kind above needs one of these, in small letters. Most lines have none, and are skipped quickly.
HINTS = (b"private", b"akia", b"asia", b"ghp_", b"gho_", b"ghu_", b"ghs_", b"ghr_", b"github_pat_", b"glpat-", b"npm_", b"xox", b"hooks.slack", b"k_live_", b"k_test_",
         b"whsec_", b"sk-", b"sg.", b"aiza", b"eyj", b"://", b"passw", b"secret", b"api", b"token")
AWS_SAMPLE = "AKIAIOSFODNN7" + "EXAMPLE"  # from Amazon's own documentation


def worth_reading(data):
    """Where the lines begin that contain a hint. Searching a whole block at once is much faster than line by line."""
    low, starts = data.lower(), set()
    for hint in HINTS:
        at = low.find(hint)
        while at >= 0:
            starts.add(low.rfind(b"\n", 0, at) + 1)
            end = low.find(b"\n", at)
            at = low.find(hint, end) if end >= 0 else -1
    return starts


def secrets(text, locked):
    """Yields (kind, value). The value is only for comparing, and is never printed."""
    for kind, rx in KINDS:
        if locked and kind in GENERIC:
            continue
        for m in rx.finditer(text):
            value = m.group(1) if m.groups() else m.group(0)
            if kind in GENERIC and DUMMY.search(value) or value == AWS_SAMPLE:
                continue
            if kind == "Supabase service key":  # the "anon" key looks the same and is public
                try:
                    if b"service_role" not in base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)):
                        continue
                except ValueError:
                    continue
            yield kind, value


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
    if r.returncode:
        stop(f"git {args[0]} failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return os.fsdecode(r.stdout) if "-z" in args else r.stdout.decode("utf-8", "replace").strip()


def stop(message):
    print(message, file=sys.stderr)
    raise SystemExit(2)


def in_files(root):
    """Yields (path, line, kind, value) for files that are in git or could be added."""
    for path in dict.fromkeys(git("ls-files", "-co", "--exclude-standard", "-z", cwd=root).split("\0")):
        full = os.path.join(root, path)
        if not path or os.path.islink(full) or not os.path.isfile(full):
            continue
        if FILE.search(path):
            yield path, 0, "file that often holds secrets", path
        try:
            with open(full, "rb") as f:
                data = f.read()
        except OSError as e:
            stop(f"Could not read {path}: {e.strerror}")
        if b"\0" in data[:8000]:
            continue
        n, last, locked = 1, 0, LOCK.search(path)
        for start in sorted(worth_reading(data)):
            n, last = n + data.count(b"\n", last, start), start
            end = data.find(b"\n", start)
            for kind, value in secrets(data[start:end if end >= 0 else None].decode("utf-8", "replace").rstrip("\r"), locked):
                yield path, n, kind, value


def lines_of(stream):
    """Yields (line, worth reading) from a long stream, block by block."""
    while block := stream.read(1 << 22):
        block += stream.readline()
        starts, at = worth_reading(block), 0
        for line in block.split(b"\n"):
            yield line, at in starts
            at += len(line) + 1


def in_history(root):
    """Yields (path, line, kind, value, commit), oldest commit first."""
    p = subprocess.Popen(
        ["git", "-c", "core.quotepath=off", "-c", "log.showRoot=true", "log", "--all", "--reverse", "--topo-order", "-p", "--unified=0",
         "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "--diff-merges=first-parent", "--no-notes", "--no-show-signature",
         "--src-prefix=a/", "--dst-prefix=b/", "--format=commit %H"], cwd=root, stdout=subprocess.PIPE)
    commit = path = ""
    locked, n, minus, plus = None, 0, 0, 0
    for raw, look in lines_of(p.stdout):
        # Inside a block, the counts decide what a line is: its text can look like a header.
        if minus and raw.startswith(b"-"):
            minus -= 1
        elif plus and raw.startswith(b"+"):
            if look:
                for kind, value in secrets(raw[1:].decode("utf-8", "replace").rstrip("\r"), locked):
                    yield path, n, kind, value, commit
            plus, n = plus - 1, n + 1
        elif raw.startswith(b"@@ "):
            m = re.match(rb"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", raw)
            minus, n, plus = int(m[1] or 1), int(m[2]), int(m[3] or 1)
        elif raw.startswith(b"commit "):
            commit = raw[7:].decode()
        elif raw.startswith(b"diff --git "):
            both = raw[11:].decode("utf-8", "replace")  # the same path twice, as renames are off
            path = both[len(both) // 2 + 1:].strip('"')[2:]
            locked = LOCK.search(path)
            if FILE.search(path):
                yield path, 0, "file that often holds secrets", path, commit
    if p.wait():
        stop("git log failed, so the history was not searched completely.")


def read_allowed(name):
    try:
        with open(name, encoding="utf-8") as f:
            return {x for x in (re.split(r"\s+#|^#", line)[0].strip() for line in f) if x}
    except OSError as e:
        stop(f"Could not read {name}: {e.strerror}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-history", action="store_true", help="only the files as they are now")
    ap.add_argument("--allow", metavar="FILE", help="places that were checked and are harmless")
    a = ap.parse_args()
    for out in (sys.stdout, sys.stderr):
        out.reconfigure(errors="backslashreplace")
    allowed = read_allowed(a.allow) if a.allow else set()
    root = git("rev-parse", "--show-toplevel")

    now = {}
    for path, n, kind, value in in_files(root):
        now.setdefault((path, kind, value), n)
    found = {}
    if not a.no_history:
        for path, n, kind, value, commit in in_history(root):
            found.setdefault((path, kind, value), (n, commit[:12]))
    for key, n in now.items():
        found.setdefault(key, (n, "files" if a.no_history else "uncommitted"))

    rows, values = {}, set()
    left_out = 0
    for (path, kind, value), (n, commit) in found.items():
        place = f"{path}{f':{n}' if n else ''}@{commit}"
        if place in allowed:
            left_out += 1
            continue
        here = now.get((path, kind, value))
        state = "only in the history" if here is None else f"still there, line {here}" if here else "still there"
        values.add((kind, value))
        rows[place, kind] = (here is None, bool(EXAMPLE.search(path)), place, kind, state)
    for _, example, place, kind, state in sorted(rows.values()):
        print(f"{place}  {kind}, {state}{', perhaps an example' if example else ''}")

    shallow = not a.no_history and git("rev-parse", "--is-shallow-repository") == "true"
    print(f"\n{len(rows)} place(s) to look at" + (f", {left_out} left out by --allow" if left_out else "") + ".")
    if len(values) < len(rows):
        print(f"The same value is in several places: there are only {len(values)} different ones.")
    if rows:
        print("A real key must be replaced at its service. Removing it from the code is not enough.")
    if shallow:
        print("This copy has only a part of the history. Run `git fetch --unshallow` first (in GitHub Actions: fetch-depth: 0).")
    raise SystemExit(1 if rows else 2 if shallow else 0)


if __name__ == "__main__":
    main()
