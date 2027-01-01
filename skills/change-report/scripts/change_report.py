#!/usr/bin/env python3
"""Turn a range of commits into change-report.md and change-report.html.

  change_report.py --draft-notes notes.json      lists the commits, ready to be explained
  change_report.py --notes notes.json --out enhancement-reports

Starts at --base. Without it: where new_branch.py started this branch, or else where
the branch left the default branch. Only reads the repository. Author names and
e-mail addresses are left out. Needs nothing but git and Python 3.9 or newer.
"""
import argparse
import html
import json
import os
import re
import subprocess

LOCK = re.compile(r"(^|/)(package-lock\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|bun\.lockb?|Podfile\.lock|Gemfile\.lock|poetry\.lock|uv\.lock|Cargo\.lock|composer\.lock|go\.sum|pubspec\.lock|Package\.resolved)$")
MANIFEST = re.compile(r"(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml|Podfile|Gemfile|Cargo\.toml|go\.mod|composer\.json|pubspec\.yaml|build\.gradle(\.kts)?|libs\.versions\.toml|Package\.swift)$")
TEST = re.compile(r"(^|/)(tests?|__tests__|specs?|e2e|androidTest)/|[._-](test|spec)\.[a-z]+$|(^|/)test_[^/]+\.py$|Tests?\.(swift|kt|java|cs)$", re.I)
DOC = re.compile(r"\.(md|mdx|rst|adoc|txt)$|(^|/)docs?/", re.I)
ASSET = re.compile(r"\.(png|jpe?g|gif|webp|svg|ico|icns|ttf|otf|woff2?|mp[34]|wav|mov|pdf|tflite|onnx|mlmodel)$", re.I)
CODE = re.compile(r"\.(tsx?|jsx?|mjs|cjs|py|swift|kt|java|m|mm|c|cc|cpp|h|rs|go|rb|php|cs|dart|vue|svelte|css|scss|html|sql|sh)$", re.I)
ENV = re.compile(r"(^|/)\.env(\.(?!example$|sample$|template$)[^/]+)?$|\.(pem|p8|p12|jks|keystore|mobileprovision)$|(^|/)(credentials|service-account)[^/]*\.json$", re.I)
EMAIL = re.compile(r"<?[\w.+-]+@[\w-]+\.[\w.-]*\w>?")
SECRET = [
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("an access key", re.compile(r"\b(AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[0-9A-Za-z]{30,}|github_pat_\w{30,}|xox[abprs]-[0-9A-Za-z-]{10,}|sk[-_](live_|test_|ant-|proj-)?[0-9A-Za-z_-]{20,}|(appl|goog)_[0-9A-Za-z]{20,})")),
    ("a password or secret in the text", re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s$<{]{12,}[\"']")),
]
WATCH = [
    ("Permissions or app settings changed", "Stores review these, and people see them as questions.", re.compile(r"(^|/)(AndroidManifest\.xml|[^/]*Info\.plist|[^/]*\.entitlements|app\.json|app\.config\.[jt]s|manifest\.json)$")),
    ("Database or stored data may have changed", "Check that an update from the old version keeps people's data.", re.compile(r"(^|/)migrations?/|schema\.(sql|prisma|graphql)$|\.sql$", re.I)),
    ("Build or release steps changed", "Run a full release build, not only the tests.", re.compile(r"(^|/)(\.github/workflows/|\.gitlab-ci\.yml|Dockerfile|Jenkinsfile|fastlane/|eas\.json|metro\.config|babel\.config|vite\.config|webpack\.config|next\.config)")),
]


def git(*args, check=True):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True)
    if check and r.returncode:
        raise SystemExit(f"git {args[0]} failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""


def find_base(head):
    name = git("symbolic-ref", "--short", "-q", "HEAD", check=False).strip()
    mark = git("config", "--get", f"branch.{name}.enhancebase", check=False).strip() if name else ""
    if mark:
        return mark, "where this work branch started"
    remote = git("symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", check=False).strip()
    for ref in (remote, "origin/main", "origin/master", "main", "master"):
        if ref and git("rev-parse", "--verify", "-q", ref, check=False):
            base = git("merge-base", ref, head, check=False).strip()
            if base:
                return base, f"where the branch left {ref}"
    raise SystemExit("Could not tell where the work began. Say it with --base.")


def kind(path):
    for name, rx in (("Lock files", LOCK), ("Dependencies", MANIFEST), ("Tests", TEST), ("Documents", DOC), ("Pictures and media", ASSET), ("Code", CODE)):
        if rx.search(path):
            return name
    return "Settings and other"


def files_between(a, b):
    """[{path, old, state, plus, minus, binary}]"""
    parts = git("diff", "--numstat", "-z", "-M", a, b).split("\0")
    out, i = {}, 0
    while i < len(parts) and parts[i]:
        plus, minus, path = parts[i].split("\t", 2)
        old = None
        i += 1
        if not path:
            old, path = parts[i], parts[i + 1]
            i += 2
        out[path] = dict(path=path, old=old, state="renamed" if old else "changed", binary=plus == "-",
                         plus=0 if plus == "-" else int(plus), minus=0 if minus == "-" else int(minus))
    parts = git("diff", "--name-status", "-z", "-M", a, b).split("\0")
    i = 0
    while i < len(parts) and parts[i]:
        s = parts[i][0]
        step = 3 if s in "RC" else 2
        path = parts[i + step - 1]
        if path in out and s in "AD":
            out[path]["state"] = "new" if s == "A" else "deleted"
        i += step
    return list(out.values())


def added_lines(a, b):
    """(path, line number, text) for every added line."""
    path, n = None, 0
    for line in git("diff", "--unified=0", "--no-color", "--no-ext-diff", a, b).splitlines():
        if line.startswith("+++ "):
            path = line[6:].rstrip("\t") if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            n = int(m.group(1)) if m else 0
        elif line.startswith("+") and path:
            yield path, n, line[1:]
            n += 1


def packages(a, b, files):
    rows = []
    for f in files:
        if not re.search(r"(^|/)package\.json$", f["path"]):
            continue
        sides = []
        for ref, path in ((a, f["old"] or f["path"]), (b, f["path"])):
            try:
                j = json.loads(git("show", f"{ref}:{path}", check=False) or "{}")
            except ValueError:
                j = {}
            sides.append({k: v for group in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies") for k, v in (j.get(group) or {}).items()})
        for name in sorted(set(sides[0]) | set(sides[1])):
            old, new = sides[0].get(name), sides[1].get(name)
            if old != new:
                rows.append((name, old or "–", new or "removed", f["path"]))
    return rows


def secrets_in(commits):
    """Looks at every commit by itself: what was added and removed again is still in the history."""
    o = []
    for c in commits:
        short = c["sha"][:9]
        o += [f"{f['path']} (in {short})" for f in c["files"] if f["state"] != "deleted" and ENV.search(f["path"])]
        for path, n, text in added_lines(c["sha"] + "^", c["sha"]) if c["files"] else []:
            if not LOCK.search(path):
                o += [f"{path}:{n} ({name}, in {short})" for name, rx in SECRET if rx.search(text)][:1]
    return o


def findings(a, b, files, commits):
    """[(level, title, why, [places])]. Never holds the text of a possible secret."""
    o = []
    left, marks = [], []
    for path, n, text in added_lines(a, b):
        where = f"{path}:{n}"
        if re.match(r"(<{7}|>{7}) ", text):
            marks.append(where)
        if CODE.search(path) and not TEST.search(path) and re.search(r"\b(TODO|FIXME|XXX)\b|\bconsole\.log\(|\bdebugger\b", text):
            left.append(where)
    live = [f for f in files if f["state"] != "deleted"]
    secrets = secrets_in(commits)
    if secrets:
        o.append(("stop", "Possible secrets", "Look at each place before pushing. What was pushed once counts as public, even after it is deleted.", secrets))
    if marks:
        o.append(("stop", "Unfinished merge", "Merge marks were left in the code.", marks))
    code = [f for f in files if kind(f["path"]) == "Code"]
    if code and not any(kind(f["path"]) == "Tests" for f in files):
        o.append(("look", "Code changed, but no test did", "Either the old tests cover it, or a test is missing. Say which.", [f"{len(code)} code file(s)"]))
    gone = [f["path"] for f in files if f["state"] == "deleted" and kind(f["path"]) == "Tests"]
    if gone:
        o.append(("look", "Tests were deleted", "Make sure what they guarded is still tested.", gone))
    for title, why, rx in WATCH:
        hit = [f["path"] for f in files if rx.search(f["path"])]
        if hit:
            o.append(("look", title, why, hit))
    deps = [f["path"] for f in files if MANIFEST.search(f["path"]) or LOCK.search(f["path"])]
    if deps:
        o.append(("look", "Dependencies changed", "Each new one is code from somebody else. Check that it is wanted, and not the side effect of a tool.", deps))
    big = []
    for f in live:
        if f["binary"]:
            size = git("cat-file", "-s", f"{b}:{f['path']}", check=False).strip()
            if size and int(size) > 1_000_000:
                big.append(f"{f['path']} ({int(size) / 1e6:.1f} MB)")
    if big:
        o.append(("look", "Large files", "They stay in the history for good, and may make the app larger.", big))
    if left:
        o.append(("look", "Notes or test output left in the code", "Finish them, or say why they stay.", left))
    return o


def collect(a):
    head = git("rev-parse", "--verify", a.head + "^{commit}").strip()
    if a.base:
        base, why = git("rev-parse", "--verify", a.base + "^{commit}").strip(), f"given: {a.base}"
    else:
        base, why = find_base(head)
    # What the branch itself did, even when the base moved on since.
    base = git("merge-base", base, head, check=False).strip() or base
    commits = []
    for block in git("log", "--reverse", "--no-merges", "--format=%H%x1f%s%x1f%b%x1e", f"{base}..{head}").split("\x1e"):
        if block.strip():
            sha, subject, body = block.strip("\n").split("\x1f")
            body = "\n".join(x for x in body.strip().splitlines() if not re.match(r"[a-z-]+-by: ", x, re.I))
            body = EMAIL.sub("(e-mail left out)", body).strip()
            subject = EMAIL.sub("(e-mail left out)", subject)
            commits.append(dict(sha=sha, subject=subject, body=body, files=files_between(sha + "^", sha) if git("rev-parse", "-q", "--verify", sha + "^", check=False) else []))
    files = files_between(base, head)
    out = os.path.relpath(os.path.abspath(a.out), git("rev-parse", "--show-toplevel").strip())
    loose = [x for x in git("status", "--porcelain").splitlines() if not x[3:].strip('"').startswith(out)]
    return dict(base=base, head=head, why=why, commits=commits, files=files, loose=loose,
                packages=packages(base, head, files), findings=findings(base, head, files, commits),
                branch=git("symbolic-ref", "--short", "-q", "HEAD", check=False).strip() or head[:9])


def groups(files, key):
    g = {}
    for f in files:
        r = g.setdefault(key(f["path"]), [0, 0, 0])
        r[0] += 1
        r[1] += f["plus"]
        r[2] += f["minus"]
    return sorted(g.items(), key=lambda x: -(x[1][1] + x[1][2]))


def area(path):
    p = path.split("/")
    return "/".join(p[:2]) if len(p) > 2 else p[0] if len(p) > 1 else "(top folder)"


def note_of(notes, sha):
    for k, v in (notes.get("commits") or {}).items():
        if len(k) >= 7 and sha.startswith(k):
            return v if isinstance(v, dict) else {"why": v}
    return {}


def blocks(c, n):
    """The report as simple parts, so that both formats say the same."""
    files = c["files"]
    plus, minus = sum(f["plus"] for f in files), sum(f["minus"] for f in files)
    o = [("h1", n.get("title") or "Change report")]
    if n.get("example"):
        o.append(("note", "Example from a made-up project, to show what the report looks like."))
    if n.get("summary"):
        o.append(("p", n["summary"]))
    o.append(("p", f"{len(c['commits'])} commit(s) on {c['branch']} changed {len(files)} file(s): {plus:,} lines added, {minus:,} removed. "
                   f"Compared with {c['base'][:9]} ({c['why']})."))
    if n.get("for_users"):
        o += [("h2", "What people will notice"), ("ul", n["for_users"])]
    stop = [f for f in c["findings"] if f[0] == "stop"]
    look = [f for f in c["findings"] if f[0] == "look"]
    o.append(("h2", "Check before merging"))
    if stop or look:
        o.append(("p", "Found by a simple search. Each one is a reason to look, not proof of a mistake."))
        answers = n.get("findings") or {}
        o.append(("table", ["", "What", "Why it matters", "Where", "Answer"],
                  [["⛔ Stop" if lv == "stop" else "👀 Look", t, why, ", ".join(pl[:8]) + (f" and {len(pl) - 8} more" if len(pl) > 8 else ""), answers.get(t, "open")] for lv, t, why, pl in stop + look]))
    else:
        o.append(("p", "The automatic search found nothing unusual. It does not replace reading the code."))
    if n.get("tested"):
        o += [("h2", "Tested"), ("table", ["What", "Result"], [[x.get("what", ""), x.get("result", "")] for x in n["tested"]])]
    o.append(("h2", "Not tested"))
    o.append(("ul", n["not_tested"]) if n.get("not_tested") else ("p", "Nothing was written down here. Ask, before taking that as \"everything was tested\"."))
    o.append(("h2", "Commit by commit"))
    for x in c["commits"]:
        y = note_of(n, x["sha"])
        p, m = sum(f["plus"] for f in x["files"]), sum(f["minus"] for f in x["files"])
        o.append(("h3", x["subject"]))
        o.append(("small", f"{x['sha'][:9]} · {len(x['files'])} file(s) · +{p:,} −{m:,}"))
        text = y.get("why") or x["body"]
        o.append(("p", text or "Not explained yet."))
        if y.get("check"):
            o.append(("p", "How to check it: " + y["check"]))
        names = [f["path"] for f in x["files"]]
        o.append(("small", ", ".join(names[:10]) + (f" and {len(names) - 10} more" if len(names) > 10 else "")))
    if c["packages"]:
        o += [("h2", "Packages"), ("table", ["Package", "Before", "After", "In"], [list(r) for r in c["packages"]])]
    o += [("h2", "Where the changes are"), ("bars", groups(files, area)[:12]),
          ("h2", "What kind of files"), ("table", ["Kind", "Files", "Added", "Removed"], [[k, v[0], f"{v[1]:,}", f"{v[2]:,}"] for k, v in groups(files, kind)]),
          ("h2", "Every file"), ("table", ["File", "State", "Added", "Removed"],
           [[(f["old"] + " → " if f["old"] else "") + f["path"], f["state"], "media" if f["binary"] else f["plus"], "media" if f["binary"] else f["minus"]] for f in files])]
    if c["loose"]:
        o += [("h2", "Not committed"), ("p", "These were changed on the computer but are in no commit, so they are not part of this report:"), ("ul", c["loose"][:40])]
    return o


def markdown(bs):
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ") or " "
    o = []
    for b in bs:
        k, v = b[0], b[1]
        if k in ("h1", "h2", "h3"):
            o.append("#" * int(k[1]) + " " + v)
        elif k == "note":
            o.append(f"> **{v}**")
        elif k == "small":
            o.append(f"_{v}_" if v else "")
        elif k == "p":
            o.append(v)
        elif k == "ul":
            o.append("\n".join(f"- {x}" for x in v))
        elif k == "table":
            o.append("\n".join(["| " + " | ".join(cell(x) for x in v) + " |", "|" + " --- |" * len(v)] + ["| " + " | ".join(cell(x) for x in r) + " |" for r in b[2]]))
        elif k == "bars":
            o.append("\n".join(["| Folder | Files | Added | Removed |", "| --- | ---: | ---: | ---: |"] + [f"| {cell(n)} | {r[0]} | {r[1]:,} | {r[2]:,} |" for n, r in v]))
    return "\n\n".join(x for x in o if x) + "\n"


CSS = """
:root{color-scheme:light;--page:#f6f6f5;--card:#fff;--ink:#191919;--soft:#5f5f5f;--line:#e4e4e2;--plus:#257de0;--minus:#9a9a98;--warn:#7a5200}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--page:#111;--card:#191919;--ink:#efefef;--soft:#a5a5a5;--line:#333;--plus:#338ced;--minus:#8a8a88;--warn:#fbb315}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:960px;margin:0 auto;padding:40px 20px 64px}h1{font-size:30px;line-height:1.2;margin:0 0 8px}h2{font-size:20px;margin:40px 0 12px}h3{font-size:16px;margin:24px 0 2px}
p{margin:0 0 10px;max-width:70ch;white-space:pre-line;overflow-wrap:anywhere}.small{color:var(--soft);font-size:14px;margin:0 0 8px}li{margin-bottom:6px;max-width:70ch;overflow-wrap:anywhere}
.note{border-left:4px solid var(--warn);padding:10px 14px;background:var(--card);margin:16px 0}.wide{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:8px 14px 8px 0;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:break-word;min-width:64px}th{color:var(--soft);font-weight:600}
.key{display:flex;gap:20px;font-size:14px;color:var(--soft);margin-bottom:8px}.key i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
.bar{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr) 130px;gap:16px;align-items:center;padding:6px 0;font-size:14px;font-variant-numeric:tabular-nums}.bar b{font-weight:600;overflow-wrap:anywhere}
.t{display:flex;gap:2px;height:14px}.t span{display:block;height:100%;min-width:2px}.t span:last-child{border-radius:0 4px 4px 0}.soft{color:var(--soft)}
@media(max-width:640px){.bar{grid-template-columns:1fr;gap:2px}}@media print{body{background:#fff}}
"""


def page(bs):
    e = lambda s: html.escape(str(s), True)
    o = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(bs[0][1])}</title><style>{CSS}</style></head><body><main>']
    for b in bs:
        k, v = b[0], b[1]
        if k in ("h1", "h2", "h3", "p"):
            o.append(f"<{k}>{e(v)}</{k}>")
        elif k in ("small", "note"):
            o.append(f'<p class="{k}">{e(v)}</p>')
        elif k == "ul":
            o.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul>")
        elif k == "table":
            o.append('<div class="wide"><table><thead><tr>' + "".join(f"<th>{e(x)}</th>" for x in v) + "</tr></thead><tbody>" +
                     "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in b[2]) + "</tbody></table></div>")
        elif k == "bars":
            top = max([r[1] + r[2] for _, r in v] or [1]) or 1
            o.append('<div class="key"><span><i style="background:var(--plus)"></i>Lines added</span><span><i style="background:var(--minus)"></i>Lines removed</span></div>')
            for name, r in v:
                parts = "".join(f'<span style="width:{n / top * 100:.2f}%;background:var(--{c})"></span>' for n, c in ((r[1], "plus"), (r[2], "minus")) if n)
                o.append(f'<div class="bar" title="{e(name)}: {r[0]} file(s), {r[1]:,} lines added, {r[2]:,} removed"><b>{e(name)}</b><div class="t">{parts}</div><span class="soft">+{r[1]:,} −{r[2]:,}</span></div>')
    return "".join(o) + "</main></body></html>"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base")
    p.add_argument("--head", default="HEAD")
    p.add_argument("--notes", help="explanations, in the format --draft-notes writes")
    p.add_argument("--draft-notes", metavar="FILE", help="write an empty notes file for these commits, and stop")
    p.add_argument("--out", default="enhancement-reports")
    a = p.parse_args()
    if not git("rev-parse", "--is-inside-work-tree", check=False):
        raise SystemExit("This folder is not a git repository.")
    c = collect(a)
    if not c["commits"]:
        raise SystemExit(f"There are no commits after {c['base'][:9]} ({c['why']}). Commit the work, or say --base.")
    if a.draft_notes:
        if os.path.exists(a.draft_notes):
            raise SystemExit(f"{a.draft_notes} exists already, and may hold your explanations. Choose another name.")
        os.makedirs(os.path.dirname(os.path.abspath(a.draft_notes)), exist_ok=True)
        with open(a.draft_notes, "w", encoding="utf-8") as f:
            json.dump(dict(title="Change report", summary="", for_users=[], tested=[dict(what="", result="")], not_tested=[],
                           findings={t: "open" for _, t, _, _ in c["findings"]},
                           commits={x["sha"][:9]: dict(subject=x["subject"], why="", check="") for x in c["commits"]}), f, indent=2, ensure_ascii=False)
            f.write("\n")
        print("wrote", a.draft_notes, "- fill it in, then run again with --notes")
        return 0
    notes = {}
    if a.notes:
        with open(a.notes, encoding="utf-8") as f:
            notes = json.load(f)
        notes["tested"] = [x for x in notes.get("tested") or [] if x.get("what")]
    bs = blocks(c, notes)
    os.makedirs(a.out, exist_ok=True)
    for name, text in (("change-report.md", markdown(bs)), ("change-report.html", page(bs))):
        with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote", os.path.join(a.out, name))
    silent = [x["sha"][:9] for x in c["commits"] if not (note_of(notes, x["sha"]).get("why") or x["body"])]
    if silent:
        print("Commits without an explanation:", ", ".join(silent))
    for lv, t, _, pl in c["findings"]:
        print(f"{'STOP' if lv == 'stop' else 'look'}: {t} ({len(pl)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
