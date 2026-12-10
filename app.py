"""Assessment Studio: minutes -> as-is process -> pain points -> option scoring."""
import html, json, os, random
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from demo import DEMO

NAVY, BLUE, ORANGE, TEAL, GREY = "#08233F", "#0B63CE", "#E8641E", "#008C7A", "#8795A6"
LANES = [BLUE, TEAL, "#B7791F", "#A23B5A", "#4A5A70"]
MODEL = os.getenv("MODEL", "claude-sonnet-5-5")
esc = lambda s: html.escape(str(s if s is not None else ""))

st.set_page_config("Assessment Studio", ":material/account_tree:", layout="wide")
st.html(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&display=swap');
html,body,.stApp,button,input,textarea,h1,h2,h3{{font-family:Sora,sans-serif}}
.block-container{{padding-top:1rem;max-width:1500px}} header[data-testid=stHeader]{{background:transparent}}
.hero{{background:{NAVY};color:#fff;padding:30px 36px;margin-top:28px;border-bottom:8px solid {ORANGE}}}
.hero h1{{color:#fff;margin:0;font-size:40px;letter-spacing:-1px}} .hero p{{margin:6px 0 0;color:#BFD3EA}}
button[data-baseweb=tab] p{{font-size:17px;font-weight:600}}
</style>""")

def ask(prompt):
    import anthropic
    key = os.getenv("ANTHROPIC_API_KEY") or st.secrets["ANTHROPIC_API_KEY"]
    r = anthropic.Anthropic(api_key=key).messages.create(
        model=MODEL, max_tokens=12000, messages=[{"role": "user", "content": prompt + "\nReply with JSON only, in English."}])
    t = "".join(b.text for b in r.content if b.type == "text")
    return json.loads(t[t.find("{"):t.rfind("}") + 1])

def load(d):
    s = st.session_state
    s.d, s.v = d, s.get("v", 0) + 1

def analyse(minutes):
    p = ask('Extract the as-is process (people, process, data, technology) from the minutes. Format: {"lanes":[actor],'
            '"nodes":[{"id":str,"lane":lane index,"type":"start|task|decision|end","label":max 5 words,"system":str,'
            '"next":[{"to":id,"label":str}]}],"issues":[{"kind":"Pain|Ambition","step":node id,"text":str,"quote":exact words}]}. '
            'Nodes in process order. Facts from the minutes only.\n' + minutes)
    cur = st.session_state.d
    r = ask('Act as an impartial MDM consultant. Score each option per driver, 1 = little value or very hard, 5 = high value or easy. '
            'Compare options with each other and do not favour any. If an external decision (e.g. PLM role) would change scores, '
            'return 2 scenarios, otherwise 1. Format: {"scenarios":[{"name":str,"rows":[{"scores":[int per option],"rationale":str}]}]}, '
            'one row per driver, same order.\n' + json.dumps({"process": p, "options": cur["options"], "drivers": cur["drivers"]}))
    for sc in r["scenarios"]:
        assert len(sc["rows"]) == len(cur["drivers"]) and all(len(x["scores"]) == len(cur["options"]) for x in sc["rows"])
    load({**cur, **p, "scenarios": r["scenarios"]})

def wrap(text, n=20):
    lines = [""]
    for w in str(text).split():
        if lines[-1] and len(lines[-1] + w) > n: lines.append("")
        lines[-1] += w + " "
    return [l.strip() for l in lines][:3]

def txt(x, y, s, size=12, fill=NAVY, weight=400):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'

def swimlane(d, issues, show):
    col, used = {}, set()
    for i, n in enumerate(d["nodes"]):
        c = max([col[p["id"]] + 1 for p in d["nodes"][:i] if any(e["to"] == n["id"] for e in p["next"])] or [0])
        while (n["lane"], c) in used: c += 1
        used.add((n["lane"], c)); col[n["id"]] = c
    by = {n["id"]: n for n in d["nodes"]}
    x = lambda n: 250 + col[n["id"]] * 210
    y = lambda n: 80 + n["lane"] * 160
    W, H = 380 + max(col.values()) * 210, 160 * len(d["lanes"])
    o = [f'<svg width="{W}" height="{H}" style="font-family:Sora,sans-serif"><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="{GREY}"/></marker></defs>']
    for i, name in enumerate(d["lanes"]):
        c = GREY if show else LANES[i % len(LANES)]
        o.append(f'<rect y="{i*160+4}" width="{W}" height="152" fill="{c}" opacity=".07"/><rect y="{i*160+4}" width="136" height="152" fill="{c}"/>')
        o += [txt(68, i*160+82+k*17, l, 13, "#fff", 700) for k, l in enumerate(wrap(name, 14))]
    for a in d["nodes"]:
        for e in a["next"]:
            b = by.get(e["to"])
            if not b: continue
            ax, ay, bx, by_ = x(a), y(a), x(b), y(b)
            if col[b["id"]] <= col[a["id"]]: path = f"M{ax} {ay+40}V{ay+68}H{bx}V{by_+42}"
            elif ay == by_: path = f"M{ax+80} {ay}H{bx-82}" if col[b["id"]] - col[a["id"]] == 1 else f"M{ax} {ay-40}V{ay-62}H{bx}V{by_-42}"
            else: path = f"M{ax} {ay+(40 if by_>ay else -40)}V{by_}H{bx-82}"
            o.append(f'<path d="{path}" fill="none" stroke="{GREY}" stroke-width="2" marker-end="url(#a)"/>')
            o.append(txt(ax+95, ay-8 if ay == by_ else ay+(58 if by_ > ay else -50), e.get("label", ""), 11, NAVY, 700))
    for n in d["nodes"]:
        cx, cy, c = x(n), y(n), GREY if show else LANES[n["lane"] % len(LANES)]
        end = n["type"] in ("start", "end")
        if n["type"] == "decision":
            o.append(f'<path d="M{cx-80} {cy}L{cx} {cy-42}L{cx+80} {cy}L{cx} {cy+42}z" fill="#fff" stroke="{GREY if show else ORANGE}" stroke-width="2"/>')
        else:
            o.append(f'<rect x="{cx-80}" y="{cy-40}" width="160" height="80" rx="{40 if end else 6}" fill="{c if end else "#fff"}" stroke="{c}" stroke-width="1.5"/>')
            if not end: o.append(f'<rect x="{cx-80}" y="{cy-40}" width="6" height="80" fill="{c}"/>')
        lines = wrap(n["label"], 18)
        o += [txt(cx, cy - len(lines)*7 + 8 + k*15, l, 12, "#fff" if end else NAVY, 600) for k, l in enumerate(lines)]
        if n.get("system") and n["type"] == "task": o.append(txt(cx, cy+33, n["system"], 9, GREY))
        if show:
            for k, (num, row) in enumerate([(i+1, r) for i, r in enumerate(issues) if r.get("step") == n["id"]]):
                px = cx - 66 + k*30
                o.append(f'<g><title>{esc(row.get("text"))}</title><circle cx="{px}" cy="{cy-42}" r="14" fill="{ORANGE if row.get("kind")=="Pain" else BLUE}" stroke="#fff" stroke-width="3"/>{txt(px, cy-38, num, 12, "#fff", 700)}</g>')
    return "".join(o) + "</svg>", H

if "d" not in st.session_state: load(DEMO)
d, v = st.session_state.d, st.session_state.v
st.html('<div class="hero"><h1>Assessment Studio</h1><p>From workshop minutes to a defensible target recommendation</p></div>')

with st.sidebar:
    st.header("Workshop minutes")
    files = st.file_uploader("Text files", type=["txt", "md"], accept_multiple_files=True)
    notes = st.text_area("Or paste notes", d["minutes"], height=260)
    if st.button("Generate assessment", type="primary", icon=":material/play_arrow:", use_container_width=True):
        minutes = "\n".join(f.getvalue().decode("utf-8", "ignore") for f in files) or notes
        try:
            with st.spinner("Reading minutes and scoring options"):
                d["minutes"] = minutes; analyse(minutes)
            st.rerun()
        except Exception as ex:
            st.error(f"Analysis failed, nothing was changed. {type(ex).__name__}: {ex}")

t1, t2, t3 = st.tabs([":material/account_tree: As-is process", ":material/tune: Scorecard", ":material/insights: Recommendation"])
with t1:
    show = st.toggle("Pain point view")
    chart = st.container()
    st.subheader("Pain points and ambitions")
    issues = st.data_editor(pd.DataFrame(d["issues"], columns=["kind", "step", "text", "quote"]), key=f"i{v}",
        num_rows="dynamic", use_container_width=True, column_config={
            "kind": st.column_config.SelectboxColumn("Type", options=["Pain", "Ambition"]),
            "step": st.column_config.SelectboxColumn("Step", options=[n["id"] for n in d["nodes"]]),
            "text": st.column_config.TextColumn("Description", width="large"), "quote": "Evidence in minutes"}).to_dict("records")
    with chart:
        svg, h = swimlane(d, issues, show)
        components.html(f'<body style="margin:0;background:#fff">{svg}</body>', height=h+30, scrolling=True)
    st.caption("Steps: " + ", ".join(f'{n["id"]} = {n["label"]}' for n in d["nodes"]))

opts = d["options"]
scored = {}
with t2:
    st.caption("1 = little value or very hard, 5 = high value or easy. Add or delete rows; weights are normalised.")
    for k, (tab, sc) in enumerate(zip(st.tabs([s["name"] for s in d["scenarios"]]), d["scenarios"])):
        rows = [{"Driver": dr[0], "Family": dr[1], "Weight": dr[2], **dict(zip(opts, r["scores"])), "Rationale": r["rationale"]}
                for dr, r in zip(d["drivers"], sc["rows"])]
        cfg = {o: st.column_config.NumberColumn(min_value=1, max_value=5, step=1) for o in opts}
        cfg["Rationale"] = st.column_config.TextColumn(width="large")
        scored[sc["name"]] = tab.data_editor(pd.DataFrame(rows), key=f"s{v}_{k}", num_rows="dynamic", column_config=cfg,
                                             use_container_width=True, hide_index=True)
    name = st.text_input("New scenario name")
    if st.button("Add scenario", icon=":material/add:") and name and name not in scored:
        frames = list(scored.values()) + [list(scored.values())[0]]
        names = list(scored) + [name]
        drivers = frames[0]
        if any(list(f["Driver"]) != list(drivers["Driver"]) for f in frames):
            st.warning("Scenarios must share the same drivers before adding another.")
        else:
            load({**d, "issues": issues, "drivers": drivers[["Driver", "Family", "Weight"]].values.tolist(),
                  "scenarios": [{"name": n, "rows": [{"scores": [r[o] for o in opts], "rationale": r["Rationale"]}
                                 for r in f.to_dict("records")]} for n, f in zip(names, frames)]})
            st.rerun()

def total(df, o, weights=None):
    w = pd.to_numeric(df["Weight"], errors="coerce").fillna(0) if weights is None else weights
    s = pd.to_numeric(df[o], errors="coerce")
    den = w[s.notna()].sum()
    return float((s * w).sum() / den) if den else 0.0

with t3:
    for sname, df in scored.items():
        t = {o: total(df, o) for o in opts}
        rank = sorted(t, key=t.get, reverse=True)
        gap = t[rank[0]] - t[rank[1]]
        rnd, w = random.Random(7), pd.to_numeric(df["Weight"], errors="coerce").fillna(0)
        wins = 0
        for _ in range(300):
            ww = w * [rnd.uniform(.5, 1.5) for _ in w]
            wins += max(opts, key=lambda o: total(df, o, ww)) == rank[0]
        verdict = "Too close to call" if gap < .2 else f"{rank[0]} leads by {gap:.2f}"
        cards = "".join(f'<div style="flex:1;padding:18px;background:{BLUE if o==rank[0] else "#EEF3F9"};color:{"#fff" if o==rank[0] else NAVY}">'
                        f'<div>{esc(o)}</div><div style="font-size:46px;font-weight:700">{t[o]:.2f}</div>'
                        f'<div style="height:8px;background:#ffffff66"><div style="height:8px;width:{t[o]*20}%;background:{ORANGE}"></div></div></div>' for o in opts)
        st.html(f'<h2 style="color:{NAVY};background:#fff;margin:0;padding:16px 0">{esc(sname)}: {esc(verdict)}</h2><div style="display:flex;gap:8px">{cards}</div>')
        st.caption(f"{rank[0]} stays first in {wins/3:.0f}% of 300 runs with each weight varied by up to 50%.")
        # What drives the gap between the winner and the runner-up
        diff = ((pd.to_numeric(df[rank[0]], errors="coerce") - pd.to_numeric(df[rank[1]], errors="coerce")) * w / (w.sum() or 1)).fillna(0)
        m = diff.abs().max() or 1
        bars = "".join(f'<div style="display:grid;grid-template-columns:220px 1fr 60px;gap:10px;margin:5px 0;align-items:center"><span>{esc(n)}</span>'
                       f'<div style="position:relative;height:16px;background:#EEF3F9"><div style="position:absolute;height:16px;left:{50 if x>=0 else 50-abs(x)/m*50}%;width:{abs(x)/m*50}%;background:{TEAL if x>=0 else ORANGE}"></div></div><b>{x:+.2f}</b></div>'
                       for n, x in zip(df["Driver"], diff))
        st.html(f'<div style="background:#fff;color:{NAVY};padding:16px"><b>Why: {esc(rank[0])} vs {esc(rank[1])}</b>{bars}</div>')
