#!/usr/bin/env python3
"""Turn before/after measurements into performance-report.md and performance-report.html.

  performance_report.py perf.json --out enhancement-reports [--fail-on-worse]

The file format is described in SKILL.md. Needs nothing but Python 3.9 or newer.
"""
import argparse
import html
import json
import os
import statistics

MIN_RUNS = 3
SMALLEST_CHANGE = 0.03  # under 3 % nobody can tell, whatever the numbers say
VERDICT = {  # key: (sign, words, CSS class)
    "better": ("▲", "Better", "good"),
    "worse": ("▼", "Worse", "bad"),
    "same": ("=", "No clear change", "flat"),
    "few": ("?", "Too few runs", "warn"),
    "missing": ("–", "One side missing", "warn"),
}


def spread(v):
    """The range to trust: all runs, or the middle half once there are enough for that."""
    if len(v) >= 8:
        q = statistics.quantiles(v, n=4)
        return q[0], q[2]
    return min(v), max(v)


def judge(m):
    b, a = m.get("before") or [], m.get("after") or []
    r = {"before": b, "after": a, "bm": statistics.median(b) if b else None,
         "am": statistics.median(a) if a else None, "change": None}
    if not b or not a:
        r["verdict"] = "missing"
        return r
    if r["bm"]:
        r["change"] = (r["am"] - r["bm"]) / abs(r["bm"])
    if min(len(b), len(a)) < MIN_RUNS and not m.get("exact"):
        r["verdict"] = "few"
        return r
    (b0, b1), (a0, a1) = spread(b), spread(a)
    apart = a1 < b0 or a0 > b1
    small = r["change"] is not None and abs(r["change"]) < SMALLEST_CHANGE and not m.get("exact")
    if not apart or small:
        r["verdict"] = "same"
    else:
        went_down = r["am"] < r["bm"]
        r["verdict"] = "better" if went_down == (m.get("better", "lower") == "lower") else "worse"
    return r


def num(v):
    if v is None:
        return "–"
    if abs(v) >= 100:
        return f"{v:,.0f}"
    return f"{v:,.1f}".rstrip("0").rstrip(".") if abs(v) >= 1 or v == 0 else f"{v:.3g}"


def val(v, unit):
    return "–" if v is None else f"{num(v)} {unit}".strip()


def pct(c):
    return "–" if c is None else f"{'+' if c > 0 else '−' if c < 0 else ''}{abs(c) * 100:.0f} %"


def over_budget(m, r):
    if m.get("budget") is None or r["am"] is None:
        return None
    return r["am"] > m["budget"] if m.get("better", "lower") == "lower" else r["am"] < m["budget"]


def facts(d):
    rows = [("App", d.get("app")), ("Measured on", d.get("device")), ("Build", d.get("build")),
            ("Data used", d.get("data_set")), ("Before", d.get("before_label")), ("After", d.get("after_label")),
            ("Date", d.get("date")), ("How", d.get("method"))]
    return [(k, str(v)) for k, v in rows if v]


def headline(rs):
    n = {k: sum(r["verdict"] == k for r in rs) for k in VERDICT}
    parts = [f"{n['better']} better", f"{n['worse']} worse", f"{n['same']} without a clear change"]
    if n["few"] + n["missing"]:
        parts.append(f"{n['few'] + n['missing']} not proven (too few runs, or one side missing)")
    return ", ".join(parts)


HOW = (f"The numbers are medians. A change only counts as better or worse when both sides have at least {MIN_RUNS} "
       f"runs, the runs of the two sides do not overlap (from 8 runs on: their middle halves), and the difference is "
       f"at least {SMALLEST_CHANGE * 100:.0f} %. Anything else is normal variation until more runs show otherwise. "
       "Values that are the same each time, such as a file size, are marked as exact and need only one run.")


def markdown(d, pairs):
    c = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    o = [f"# {d.get('title', 'Performance report')}", ""]
    if d.get("example"):
        o += ["> **Example with made-up numbers**, to show what the report looks like.", ""]
    if d.get("summary"):
        o += [d["summary"], ""]
    o += [f"**Result:** {headline([r for _, r in pairs])}.", ""]
    o += [f"- **{k}:** {v}" for k, v in facts(d)] + ["", "## Results", ""]
    o += ["| What | Before | After | Change | Result | Limit |", "| --- | ---: | ---: | ---: | --- | --- |"]
    for m, r in pairs:
        u, b = m.get("unit", "ms"), over_budget(m, r)
        limit = "" if m.get("budget") is None else f"{val(m['budget'], u)}" + ("" if b is None else ", missed" if b else ", kept")
        o.append(f"| {c(m['name'])} | {c(val(r['bm'], u))} | {c(val(r['am'], u))} | {pct(r['change'])} "
                 f"| {VERDICT[r['verdict']][1]} | {c(limit)} |")
    o += ["", HOW, ""]
    if d.get("changes"):
        o += ["## What made the difference", ""]
        o += [f"- **{x['what']}**" + (f" (`{x['commit']}`)" if x.get("commit") else "") +
              (f": {x['effect']}" if x.get("effect") else "") for x in d["changes"]] + [""]
    for key, title in (("next", "What to do next"), ("not_measured", "Not measured")):
        if d.get(key):
            o += [f"## {title}", ""] + [f"- {x}" for x in d[key]] + [""]
    o += ["## Every run", "", "| What | Side | Runs | Lowest | Highest | All values |", "| --- | --- | ---: | ---: | ---: | --- |"]
    for m, r in pairs:
        for side in ("before", "after"):
            v = r[side]
            if v:
                o.append(f"| {c(m['name'])} | {side} | {len(v)} | {num(min(v))} | {num(max(v))} | {', '.join(num(x) for x in v)} |")
        if m.get("note"):
            o.append(f"| {c(m['name'])} | note | | | | {c(m['note'])} |")
    return "\n".join(o) + "\n"


CSS = """
:root{color-scheme:light;--page:#f6f6f5;--card:#fff;--ink:#191919;--soft:#5f5f5f;--line:#e4e4e2;--before:#9a9a98;--after:#257de0;--good:#006c10;--bad:#b3261e;--warn:#7a5200}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--page:#111;--card:#191919;--ink:#efefef;--soft:#a5a5a5;--line:#333;--before:#8a8a88;--after:#338ced;--good:#3fce54;--bad:#ff8d85;--warn:#fbb315}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:960px;margin:0 auto;padding:40px 20px 64px}h1{font-size:30px;line-height:1.2;margin:0 0 8px}h2{font-size:20px;margin:40px 0 12px}
p{margin:0 0 12px;max-width:70ch}.soft{color:var(--soft);font-size:14px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:20px 0 0;font-size:14px}dt{color:var(--soft)}dd{margin:0;overflow-wrap:anywhere}
.key{display:flex;flex-wrap:wrap;gap:8px 20px;font-size:14px;color:var(--soft);margin-bottom:8px}.key i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
h3{font-size:14px;color:var(--soft);margin:20px 0 0;font-weight:600}
.row{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,2fr) minmax(0,1.5fr);gap:8px 20px;align-items:center;padding:14px 0;border-top:1px solid var(--line)}
.name{font-weight:600;overflow-wrap:anywhere}.nums{text-align:right;font-variant-numeric:tabular-nums}.nums b{font-size:17px}
svg{display:block;width:100%;height:36px;overflow:visible}.good{color:var(--good)}.bad{color:var(--bad)}.warn{color:var(--warn)}.flat{color:var(--soft)}
.tag{font-size:14px;font-weight:600;white-space:nowrap}.note{border-left:4px solid var(--warn);padding:10px 14px;background:var(--card);margin:16px 0}
.wide{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:8px 12px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--soft);font-weight:600}
li{margin-bottom:6px;max-width:70ch}code{font-size:.9em}#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--page);padding:6px 10px;border-radius:6px;font-size:13px;display:none;max-width:260px;z-index:9}
@media(max-width:640px){.row{grid-template-columns:1fr}.nums{text-align:left}}@media print{body{background:#fff}.card,.row{break-inside:avoid}}
"""
TIP = """
const t=document.getElementById('tip');for(const g of document.querySelectorAll('[data-tip]')){
const show=(x,y)=>{t.textContent=g.dataset.tip;t.style.display='block';const r=t.getBoundingClientRect();t.style.left=Math.max(8,Math.min(x+12,innerWidth-r.width-8))+'px';t.style.top=Math.max(8,y-r.height-12)+'px'};
g.addEventListener('pointermove',e=>show(e.clientX,e.clientY));g.addEventListener('pointerleave',()=>t.style.display='none');
g.addEventListener('focus',()=>{const r=g.getBoundingClientRect();show(r.left+r.width/2,r.top)});g.addEventListener('blur',()=>t.style.display='none')}
"""


def plot(m, r):
    """Every run as a small dot, the medians as large ones, on a scale of this row's own from zero."""
    u = m.get("unit", "ms")
    budget = m.get("budget")
    everything = r["before"] + r["after"] + ([budget] if budget is not None else [])
    if not everything:
        return ""
    low, high = min(0, min(everything)), max(0, max(everything))
    at = lambda v: 2 + 96 * (v - low) / ((high - low) or 1)
    tip = "; ".join(f"{s}: {', '.join(num(x) for x in r[s])} {u}" for s in ("before", "after") if r[s])
    if budget is not None:
        tip += f"; limit: {val(budget, u)}"
    o = [f'<svg role="img" tabindex="0" aria-label="{html.escape(m["name"] + ". " + tip, True)}" data-tip="{html.escape(tip, True)}">',
         '<rect width="100%" height="36" fill="transparent"/>',
         '<line x1="2%" x2="98%" y1="18" y2="18" stroke="var(--line)"/>']
    if budget is not None:
        x = at(budget)
        o.append(f'<line x1="{x:.2f}%" x2="{x:.2f}%" y1="2" y2="34" stroke="var(--soft)" stroke-width="1.5" stroke-dasharray="6 4"/>')
    if r["bm"] is not None and r["am"] is not None:
        o.append(f'<line x1="{at(r["bm"]):.2f}%" x2="{at(r["am"]):.2f}%" y1="18" y2="18" stroke="var(--after)" stroke-width="2"/>')
    for side, y in (("before", 7), ("after", 29)):
        o += [f'<circle cx="{at(v):.2f}%" cy="{y}" r="2.5" fill="var(--{side})" opacity=".65"/>' for v in r[side]]
    for side, k in (("before", "bm"), ("after", "am")):
        if r[k] is not None:
            o.append(f'<circle cx="{at(r[k]):.2f}%" cy="18" r="6" fill="var(--{side})" stroke="var(--card)" stroke-width="2"/>')
    return "".join(o) + "</svg>"


def page(d, pairs):
    e = lambda s: html.escape(str(s))
    title = d.get("title", "Performance report")
    o = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f"<title>{e(title)}</title><style>{CSS}</style></head><body><main><h1>{e(title)}</h1>"]
    if d.get("example"):
        o.append('<p class="note"><b>Example with made-up numbers</b>, to show what the report looks like.</p>')
    if d.get("summary"):
        o.append(f"<p>{e(d['summary'])}</p>")
    o.append(f"<p><b>Result:</b> {e(headline([r for _, r in pairs]))}.</p><dl>" +
             "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in facts(d)) + "</dl>")
    o.append('<h2>Before and after</h2><div class="card"><div class="key"><span><i style="background:var(--before)"></i>Before</span>'
             '<span><i style="background:var(--after)"></i>After</span><span>Large dot: median. Small dots: single runs.</span>'
             + ("<span>Dashed line: the limit.</span>" if any(m.get("budget") is not None for m, _ in pairs) else "") +
             "<span>Each row has its own scale, from zero.</span></div>")
    groups = list(dict.fromkeys(m.get("group", "") for m, _ in pairs))
    for g in groups:
        if g:
            o.append(f"<h3>{e(g)}</h3>")
        for m, r in pairs:
            if m.get("group", "") != g:
                continue
            u = m.get("unit", "ms")
            sign, words, cls = VERDICT[r["verdict"]]
            b = over_budget(m, r)
            extra = "" if b is None else f'<div class="soft">{"Over" if b and m.get("better", "lower") == "lower" else "Under" if b else "Within"} the limit of {e(val(m["budget"], u))}</div>'
            o.append(f'<div class="row"><div><div class="name">{e(m["name"])}</div>'
                     f'<div class="soft">{"Higher" if m.get("better") == "higher" else "Lower"} is better{", exact value" if m.get("exact") else ""}</div></div><div>{plot(m, r)}</div>'
                     f'<div class="nums">{e(val(r["bm"], u))} → <b>{e(val(r["am"], u))}</b>'
                     f'<div class="tag {cls}">{sign} {words}{" · " + pct(r["change"]) if r["change"] is not None else ""}</div>{extra}</div></div>')
    o.append(f'</div><p class="soft" style="margin-top:12px">{e(HOW)}</p>')
    if d.get("changes"):
        o.append("<h2>What made the difference</h2><ul>" + "".join(
            f"<li><b>{e(x['what'])}</b>" + (f" <code>{e(x['commit'])}</code>" if x.get("commit") else "") +
            (f": {e(x['effect'])}" if x.get("effect") else "") + "</li>" for x in d["changes"]) + "</ul>")
    for key, name in (("next", "What to do next"), ("not_measured", "Not measured")):
        if d.get(key):
            o.append(f"<h2>{name}</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in d[key]) + "</ul>")
    o.append('<h2>Every run</h2><div class="wide"><table><thead><tr><th>What</th><th>Side</th><th>Runs</th><th>Lowest</th><th>Median</th><th>Highest</th><th>All values</th></tr></thead><tbody>')
    for m, r in pairs:
        u = m.get("unit", "ms")
        for side, k in (("before", "bm"), ("after", "am")):
            v = r[side]
            if v:
                o.append(f"<tr><td>{e(m['name'])}</td><td>{side}</td><td>{len(v)}</td><td>{e(val(min(v), u))}</td><td>{e(val(r[k], u))}</td>"
                         f"<td>{e(val(max(v), u))}</td><td>{', '.join(num(x) for x in v)}</td></tr>")
        if m.get("note"):
            o.append(f'<tr><td>{e(m["name"])}</td><td colspan="6">{e(m["note"])}</td></tr>')
    o.append(f'</tbody></table></div></main><div id="tip" role="status"></div><script>{TIP}</script></body></html>')
    return "".join(o)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--out", default="enhancement-reports")
    p.add_argument("--fail-on-worse", action="store_true", help="exit 1 when something got worse or went past its limit (for CI)")
    a = p.parse_args()
    with open(a.file, encoding="utf-8") as f:
        d = json.load(f)
    if not d.get("metrics"):
        p.error("the file holds no metrics yet; add some with measure.py")
    pairs = [(m, judge(m)) for m in d["metrics"]]
    os.makedirs(a.out, exist_ok=True)
    for name, text in (("performance-report.md", markdown(d, pairs)), ("performance-report.html", page(d, pairs))):
        with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote", os.path.join(a.out, name))
    print("Result:", headline([r for _, r in pairs]))
    for m, r in pairs:
        u = m.get("unit", "ms")
        print(f"  {VERDICT[r['verdict']][1]:17s} {m['name']}: {val(r['bm'], u)} -> {val(r['am'], u)} ({pct(r['change'])})")
    missing = [k for k in ("device", "build", "data_set", "method", "not_measured") if not d.get(k)]
    if missing:
        print("Still missing in the file, and worth saying:", ", ".join(missing))
    return 1 if a.fail_on_worse and any(r["verdict"] == "worse" or over_budget(m, r) for m, r in pairs) else 0


if __name__ == "__main__":
    raise SystemExit(main())
