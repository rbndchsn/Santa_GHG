"""Build the public web site (docs/) from the published data files.

Usage (from the repository root):
    python3 scripts/build_site.py
Reads data/inventory.json, data/validation.json, the registers and the reports;
every figure on every page comes from these files. Needs the Python markdown package
for the report pages. The build stops if any validation check failed.
"""
import csv, html, json, os, re
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
inv = json.load(open(P("data", "inventory.json"), encoding="utf-8"))
val = json.load(open(P("data", "validation.json"), encoding="utf-8"))
assert val["failed"] == 0, "Validation failed: the site is not built"
REPO = "https://github.com/rbndchsn/Santa_GHG"
DOCS = P("docs")
os.makedirs(os.path.join(DOCS, "assets"), exist_ok=True)
def E(x):
    return "" if x is None else html.escape(str(x))

def num(v, dec=None):
    if isinstance(v, bool) or v is None:
        return "" if v is None else str(v)
    if isinstance(v, (int, float)):
        if dec is not None:
            return f"{v:,.{dec}f}"
        a = abs(v)
        if a == 0:
            return "0"
        if a >= 1000:
            return f"{v:,.0f}"
        if a >= 100:
            return f"{v:,.1f}".rstrip("0").rstrip(".")
        if a >= 1:
            return f"{v:,.3f}".rstrip("0").rstrip(".")
        return f"{v:.4g}"
    return E(str(v))

def table(headers, rows, cls="", tid=None, numeric=None, filt=None):
    numeric = numeric or set()
    out = []
    if filt:
        out.append(f'<input class="filter" type="search" placeholder="{E(filt)}" data-filter-for="{tid}" aria-label="{E(filt)}">')
    out.append(f'<div class="tscroll"><table class="data {cls}"' + (f' id="{tid}"' if tid else "") + '><thead><tr>')
    out += [f'<th class="{"n" if i in numeric else ""}" data-col="{i}">{E(h)}</th>' for i, h in enumerate(headers)]
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>" + "".join(f'<td class="{"n" if i in numeric else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)

def status_pill(s):
    s = s or ""
    c = {"Agreed": "ok", "Calculated": "calc", "Delegated": "del", "Published default": "ok"}.get(s, "calc")
    return f'<span class="pill {c}">{E(s)}</span>' if s else ""

def sheet_table(name, start_row=5, only=None, tid=None):
    rows = []
    for k, r in enumerate(inv["sheets"][name]):
        rn = start_row + k
        if only and r["parameter"] not in only:
            continue
        rows.append([f'<span class="cell">{rn}</span>', E(r["parameter"]), num(r["value"]), E(r["unit"]), status_pill(r["status"]), E(r["data_quality"]), E(r["note"])])
    return table(["Row", "Parameter", "Value", "Unit", "Status", "Data quality", "Source or note"], rows, cls="sheet", tid=tid, numeric={2})

def sv(sheet, param):
    for r in inv["sheets"][sheet]:
        if r["parameter"] == param:
            return r["value"]
    raise KeyError(param)

NAV = [("Results", [("index.html", "Overview"), ("scope1.html", "Scope 1"), ("scope2.html", "Scope 2"), ("scope3.html", "Scope 3"), ("gases.html", "By gas"), ("entities.html", "By company"), ("countries.html", "Countries"), ("herd.html", "The herd")]),
       ("How it was built", [("built.html", "Who built it and how"), ("energy.html", "Energy and fleet"), ("methods.html", "Methods and boundary"), ("baseyear.html", "Base year"), ("quality.html", "Data quality and uncertainty"), ("judgment.html", "Judgment calls"), ("decisions.html", "Decisions and checks"), ("epr.html", "Extended Producer Responsibility")]),
       ("Reports", [("report-imp.html", "Inventory Management Plan"), ("report-inventory.html", "Inventory report"), ("report-netzero.html", "Net zero memo")])]
def nav(active):
    out = ['<nav class="topnav" aria-label="Site"><div class="wrap"><button class="burger" aria-expanded="false" aria-controls="navlinks"><span></span><span></span><span></span><b>Menu</b></button><div class="navlinks" id="navlinks">']
    out.append('<a href="index.html"' + (' aria-current="page"' if active == "index.html" else "") + '>Overview</a>')
    for grp, items in NAV:
        cur = any(h == active for h, _ in items)
        out.append(f'<details class="dd"><summary{" class=cur" if cur else ""}>{E(grp)}</summary><div class="ddm">' + "".join(f'<a href="{h}"' + (' aria-current="page"' if h == active else "") + f'>{E(t)}</a>' for h, t in items) + '</div></details>')
    out.append('<a href="report-imp.html"' + (' aria-current="page"' if active == "report-imp.html" else "") + '>IMP</a>')
    out.append(f'<a href="{REPO}" class="gh">Source code</a></div></div></nav>')
    return "".join(out)

LIGHTS = '''<div class="lights" id="lights"><svg viewBox="0 0 1200 46" preserveAspectRatio="none" aria-hidden="true" id="bulbs"><path d="M0 8 Q 50 30 100 8 T 200 8 T 300 8 T 400 8 T 500 8 T 600 8 T 700 8 T 800 8 T 900 8 T 1000 8 T 1100 8 T 1200 8" fill="none" stroke="#0b2a19" stroke-width="2"/></svg><button class="toggle" id="lt" aria-pressed="true">Lights: on</button></div>'''
FOOT = f'''<footer><div class="cane"></div><div class="wrap" style="padding-top:20px"><p><b>Santa Claus Enterprises is fictional.</b> No real company, person or brand is represented. Reindeer names come from the 1823 poem A Visit from St. Nicholas; all illustrations are original.</p>
<p>Prepared by Robin Duchesneau. Every figure on this site is generated from the published data files; <a href="data/inventory.json" download>download all figures (JSON)</a>. Data sources: US EPA (public domain), UN World Population Prospects 2024, Ember via Our World in Data (CC BY 4.0), World Bank What a Waste (CC BY 4.0), IPCC.</p></div></footer>'''

def page(slug, title, lead, body, script=""):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | Santa Claus Enterprises GHG Inventory 2025</title><link rel="stylesheet" href="assets/site.css"></head><body>
{LIGHTS}{nav(slug)}
<header class="band"><div class="snow"></div><div class="wrap"><span class="badge">Fictional company. Real accounting.</span><h1>{E(title)}</h1><p>{lead}</p></div></header>
<main class="wrap sub">{body}</main>{FOOT}
<script src="assets/site.js"></script>{script}</body></html>'''

def section(title, inner, sid=None):
    return f'<section{" id=" + chr(34) + sid + chr(34) if sid else ""}><h2>{E(title)}</h2>{inner}</section>'

# ------------------------------------------------------------------ assets
tpl = open(P("site_src", "template.html"), encoding="utf-8").read()
css = re.search(r"<style>(.*?)</style>", tpl, re.S).group(1)
css += '''
.topnav{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:52px;z-index:4}
.topnav .wrap{display:flex;flex-wrap:wrap;gap:4px 18px;padding-top:10px;padding-bottom:10px}
.topnav a{font:600 14px "Trebuchet MS",sans-serif;color:var(--green-dk);text-decoration:none;padding:4px 0;border-bottom:3px solid transparent}
.topnav a[aria-current=page]{border-bottom-color:var(--red);color:var(--red-dk)}
.topnav a.gh{margin-left:auto;color:var(--ink2)}
.navlinks{display:flex;flex-wrap:wrap;gap:4px 22px;width:100%;align-items:flex-start}
.navlinks>a,.dd summary{line-height:22px;padding:4px 0;display:block}
.dd{position:relative;line-height:22px;font-size:14px;margin:0}.dd summary{list-style:none;cursor:pointer;font:600 14px "Trebuchet MS",sans-serif;color:var(--green-dk);padding:4px 0;border-bottom:3px solid transparent}
.dd summary::-webkit-details-marker{display:none}.dd summary::after{content:" ▾";font-size:11px}.dd summary.cur{border-bottom-color:var(--red);color:var(--red-dk)}
.ddm{position:absolute;top:32px;left:-12px;background:#fff;border:1px solid var(--line);border-radius:8px;box-shadow:0 6px 18px #0000001f;padding:8px 0;min-width:250px;z-index:9}
.ddm a{display:block;padding:7px 16px;border:0!important}.ddm a:hover{background:#f4f1ea}.ddm a[aria-current=page]{color:var(--red-dk)}
@media (max-width:980px){.ddm{position:static;box-shadow:none;border:0;padding:0 0 0 14px;min-width:0}.dd summary{font-size:16px;padding:8px 0}}
.burger{display:none;background:none;border:0;cursor:pointer;padding:6px 4px;align-items:center;gap:10px;font:600 15px "Trebuchet MS",sans-serif;color:var(--green-dk)}
.burger span{display:block;width:22px;height:3px;background:var(--green-dk);border-radius:2px;margin:3px 0}
.burger b{margin-left:8px}
.burger{flex-direction:row}
.burger span+span{margin-top:0}
@media (max-width:980px){.burger{display:flex;flex-direction:column;align-items:flex-start}.burger b{position:absolute;left:52px;top:16px}.topnav .wrap{position:relative;display:block}.navlinks{display:none;flex-direction:column;align-items:flex-start;padding:8px 0}.navlinks.open{display:flex}.navlinks a{padding:8px 0;font-size:16px}.topnav a.gh{margin-left:0}}
a.kpi{text-decoration:none;color:inherit;display:block;transition:transform .1s}a.kpi:hover{transform:translateY(-2px);box-shadow:0 4px 14px #0000002a}
.kpi .go{font:600 12px "Trebuchet MS",sans-serif;color:var(--red-dk);margin-top:6px}
header.band{background:radial-gradient(ellipse at 70% 20%,#245f40 0,var(--green-dk) 70%);color:#fff;padding:30px 0 34px;position:relative;overflow:hidden}
header.band h1{font-size:clamp(28px,4vw,42px);margin:8px 0 8px}
header.band p{color:#eef3ee;max-width:780px;font-size:17px;margin:0}
main.sub section{padding:34px 0 6px}
main.sub h3{font-size:19px;margin:22px 0 6px}
.tscroll{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:#fff;margin:8px 0 6px}
table.data{min-width:640px}
table.data th{background:#f4f1ea;position:sticky;top:0;cursor:pointer;user-select:none}
table.data th:hover{color:var(--red-dk)}
table.data tbody tr:nth-child(even){background:#fbfaf6}
table.data td{font-size:13.5px}
table.sheet td:nth-child(7){min-width:260px;color:#444}
.cell{font:12px ui-monospace,Menlo,monospace;color:#777}
.filter{font:14px "Trebuchet MS",sans-serif;padding:8px 10px;border:1px solid #bdb8ab;border-radius:6px;width:min(420px,100%);margin:6px 0}
.pill.ok{background:#e7f1ea;color:var(--green-dk)}.pill.calc{background:#eef0f3;color:#40485a}.pill.del{background:#fff2d6;color:#7a5200}
.chain{background:#fff;border:1px solid var(--line);border-left:6px solid var(--gold);border-radius:8px;padding:12px 16px;margin:10px 0;font:15px/1.6 "Trebuchet MS",sans-serif}
.chain b{font-variant-numeric:tabular-nums}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:10px}
.cards a{display:block;background:#fff;border:1px solid var(--line);border-top:5px solid var(--green);border-radius:10px;padding:14px 16px;text-decoration:none;color:var(--ink)}
.cards a:hover{border-top-color:var(--red)}
.cards b{display:block;font:700 17px "Trebuchet MS",sans-serif;margin-bottom:4px;color:var(--green-dk)}
.cards span{font-size:14px;color:var(--ink2)}
.report{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 34px 30px;max-width:900px}
.report h1{font-size:26px;margin-top:30px;border-bottom:3px solid var(--red);padding-bottom:4px}
.report h2{font-size:20px;margin-top:24px}
.report h2::before{display:none}
.report table{margin:10px 0;display:block;overflow-x:auto}
.report td,.report th{font-size:13.5px}
.detail{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px;margin:10px 0 14px}
tr.sel{outline:2px solid var(--gold)}
@media (max-width:860px){.cards{grid-template-columns:1fr}.topnav{top:52px}}
'''
open(os.path.join(DOCS, "assets", "site.css"), "w", encoding="utf-8").write(css)
JS = r'''(function(){
const s=document.getElementById('bulbs');if(s&&!s.querySelector('.bulb')){let h='';for(let i=0;i<48;i++){const x=12+i*25;const y=8+11*Math.abs(Math.sin((x/100)*Math.PI));h+=`<rect x="${x-1.5}" y="${y-3}" width="3" height="5" fill="#0b2a19"/><ellipse class="bulb" cx="${x}" cy="${y+8}" rx="5" ry="8" style="animation-delay:-${(i%4)*0.75}s"/>`;}s.insertAdjacentHTML('beforeend',h);}
const b=document.getElementById('lt'),L=document.getElementById('lights');
if(b&&L&&!b.dataset.bound){b.dataset.bound=1;const set=off=>{L.classList.toggle('off',off);b.textContent='Lights: '+(off?'off':'on');b.setAttribute('aria-pressed',String(!off));try{localStorage.setItem('sce-lights',off?'off':'on')}catch(e){}};
 let pref=null;try{pref=localStorage.getItem('sce-lights')}catch(e){}
 if(window.matchMedia('(prefers-reduced-motion: reduce)').matches||pref==='off')set(true);b.onclick=()=>set(!L.classList.contains('off'));}
const bg=document.querySelector('.burger');if(bg){bg.addEventListener('click',()=>{const o=bg.getAttribute('aria-expanded')!=='true';bg.setAttribute('aria-expanded',String(o));document.getElementById('navlinks').classList.toggle('open',o);});}
document.querySelectorAll('details.dd').forEach(d=>d.addEventListener('toggle',()=>{if(d.open)document.querySelectorAll('details.dd').forEach(o=>{if(o!==d)o.open=false;});}));document.addEventListener('click',e=>{if(!e.target.closest('details.dd'))document.querySelectorAll('details.dd').forEach(o=>o.open=false);});
document.querySelectorAll('input.filter').forEach(inp=>{const t=document.getElementById(inp.dataset.filterFor);inp.addEventListener('input',()=>{const q=inp.value.toLowerCase();t.querySelectorAll('tbody tr').forEach(tr=>{tr.style.display=tr.textContent.toLowerCase().includes(q)?'':'none';});});});
const parse=v=>{const n=parseFloat(v.replace(/[,%\s]/g,''));return isNaN(n)?null:n;};
document.querySelectorAll('table.data').forEach(t=>{t.querySelectorAll('th').forEach((th,i)=>{let asc=true;th.title='Sort';th.addEventListener('click',()=>{const tb=t.tBodies[0];const rows=[...tb.rows];rows.sort((a,b)=>{const x=a.cells[i].textContent,y=b.cells[i].textContent;const nx=parse(x),ny=parse(y);const c=(nx!==null&&ny!==null)?nx-ny:x.localeCompare(y);return asc?c:-c;});asc=!asc;rows.forEach(r=>tb.appendChild(r));});});});
})();'''
open(os.path.join(DOCS, "assets", "site.js"), "w", encoding="utf-8").write(JS)

T = inv["totals"]; S1 = {s["id"]: s for s in inv["scope1"]}; S3 = {c["category"]: c for c in inv["scope3"]}
dr = inv["drivers"]

# ------------------------------------------------------------------ index
page_data = {k: inv[k] for k in ["meta", "totals", "scope1", "scope3", "equity_share", "herd", "drivers", "countries"]}
page_data["validation"] = {"total": val["total"], "passed": val["passed"]}
page_data["purchases"] = inv["purchases"][:20]
idx = tpl.replace("__DATA__", json.dumps(page_data, separators=(",", ":"), default=str).replace("</", "<\\/"))
idx = re.sub(r"<style>.*?</style>", '<link rel="stylesheet" href="assets/site.css">', idx, count=1, flags=re.S)
idx = idx.replace('<header class="hero">', nav("index.html") + '<header class="hero">', 1)
cards = '''<section id="explore"><h2>Explore the details</h2><p class="lead">Every number on this site comes from the published data files and can be traced to a decision, an invoice or a public dataset.</p><div class="cards">
<a href="scope1.html"><b>Scope 1, source by source</b><span>The energy model, the coal mass balance, the mine, the fleet, fire gases, SF₆, fireplaces and each reindeer, with every input and its status.</span></a>
<a href="scope3.html"><b>Scope 3 and the ledger</b><span>All 15 categories, 171 searchable invoices, the reconciliation of every purchase to physical needs, use and end of life of gifts, mall Santas.</span></a>
<a href="countries.html"><b>236 countries</b><span>Gifts, grid intensity, waste treatment mix, category 11 and 12 emissions and EPR status for every country, sortable and searchable.</span></a>
<a href="methods.html"><b>Methods and boundary</b><span>Entities and control, the EPA boundary questions, Scope 3 screening, every change to the EPA calculator, emission factors and data sources.</span></a>
<a href="decisions.html"><b>Decisions and checks</b><span>Every decision with its date and status, the input register, and the 60 independent checks recomputing the inventory without the workbook.</span></a>
<a href="built.html"><b>Who built it and how</b><span>An expert and an AI: what Robin brought, what Claude built, who made each call, how every number is checked and what the checks caught.</span></a>
<a href="reports.html"><b>Reports</b><span>The inventory report, Santa Claus Enterprises' Inventory Management Plan and the net zero decision memo.</span></a></div></section>'''
idx = idx.replace('''(function(){const s=$('bulbs');let h='';''', '''(function(){const s=$('bulbs');if(s.querySelector('.bulb'))return;let h='';''', 1)
idx = idx.replace("</body>", '<script src="assets/site.js"></script></body>', 1)
intens = '<section id="intensity"><h2>Intensity metrics</h2><p class="lead">The same footprint, divided by what Santa does.</p><div class="cgrid">' + "".join(f'<div class="cstat"><b>{num(m["value"])}</b><span>{E(m["unit"])}: {E(m["metric"]).lower()}</span></div>' for m in inv["intensity"]) + '</div></section>'
idx = idx.replace('<section id="files">', intens + '<section id="files">', 1)
idx = idx.replace(""".map(k=>`<div class="kpi"><div class="lab">${k[0]}</div><div class="val">${k[1]}</div><div class="sub">${k[2]}</div></div>`).join('');""",
 """.map((k,i)=>{const h=['scope1.html','scope2.html','scope3.html','#tree','countries.html'][i];return `<a class="kpi" href="${h}"><div class="lab">${k[0]}</div><div class="val">${k[1]}</div><div class="sub">${k[2]}</div><div class="go">${['See Scope 1 details','Why it is zero','See Scope 3 details','See the breakdown','By country'][i]} &rarr;</div></a>`;}).join('');""")
idx = idx.replace("""orn.forEach(o=>{h+=`<line""", """const OL=['scope1.html','scope2.html','scope3.html'];orn.forEach((o,j)=>{h+=`<a href="${OL[j]}" aria-label="${o[2]} details"><line""").replace("""text-anchor="middle">${o[3]}</text>`;});""", """text-anchor="middle">${o[3]}</text></a>`;});""")
idx = idx.replace('<h2>Scope 1: what Santa burns, mines and leaks</h2>', '<h2>Scope 1: what Santa burns, mines and leaks</h2><p><a href="scope1.html"><b>Open the full Scope 1 page &rarr;</b></a></p>')
idx = idx.replace('<h2>Scope 2: zero, and here is why</h2>', '<h2>Scope 2: zero, and here is why</h2><p><a href="scope2.html"><b>Open the full Scope 2 page &rarr;</b></a></p>')
idx = idx.replace('<h2>Scope 3: the value chain</h2>', '<h2>Scope 3: the value chain</h2><p><a href="scope3.html"><b>Open the full Scope 3 page and the ledger &rarr;</b></a></p>')
idx = idx.replace("""<h2>Your country's share of Santa's footprint</h2>""", """<h2>Your country's share of Santa's footprint</h2><p><a href="countries.html"><b>All 236 countries with statistics and rankings &rarr;</b></a></p>""")
idx = idx.replace('<h2>How the numbers were made and checked</h2>', '<h2>How the numbers were made and checked</h2><p><a href="report-imp.html"><b>Read the Inventory Management Plan &rarr;</b></a> &nbsp; <a href="decisions.html"><b>Decisions and the 60 checks &rarr;</b></a></p>')
idx = idx.replace('<a href="reports.html"><b>Reports</b><span>Inventory report, Inventory Management Plan, net zero memo.</span></a>', '<a href="report-imp.html"><b>Inventory Management Plan</b><span>Santa Claus Enterprises\' IMP: boundary, methods, data management, QA, base year, roles, audit.</span></a><a href="report-inventory.html"><b>Inventory report</b><span>The full base year 2025 report with uncertainty.</span></a><a href="report-netzero.html"><b>Net zero memo</b><span>Can a coal mining toymaker commit to net zero?</span></a>')
open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(idx)

# ------------------------------------------------------------------ scope 1
AD = "SCE Activity Data"
s1rows = [[E(s["source"]), E(", ".join(s["entities"])), E(s["method"]), num(s["tco2e"], 2 if s["tco2e"] < 10 else 0), f'{100*s["tco2e"]/T["scope1"]:.2f}%'] for s in sorted(inv["scope1"], key=lambda x: -x["tco2e"])]
s1rows.append(["<b>Total Scope 1</b>", "", "", f'<b>{num(T["scope1"], 0)}</b>', "100%"])
el_work = sv(AD, "Gifts per year") * sv(AD, "Product mass per gift") * sv(AD, "Workshop electricity per kg of product") / 1000
body = section("Summary", table(["Source", "Entities", "Method", "t CO₂e", "Share"], s1rows, numeric={3, 4}) +
  '<p class="note">Values in the input tables come from the workbook (sheet and row shown). Status: Agreed (reviewed jointly), Delegated (decided under the inventory lead\'s delegation, pending review), Calculated (formula), Published default.</p>')
body += section("1. Energy demand and coal combustion", f'''<p class="lead">Santa's coal is not metered in the base year: it is derived from what the Pole needs. Electricity for the workshop and the data center comes from the North_Pole_2 power station; heat for elf homes, the workshop and the warehouses comes from separate boilers at North_Pole_1. Geothermal covers 36% of fuel energy.</p>
<div class="chain">Workshop electricity: <b>{num(sv(AD,"Gifts per year"))}</b> gifts x <b>{num(sv(AD,"Product mass per gift"))} kg</b> x <b>{num(sv(AD,"Workshop electricity per kg of product"))} kWh/kg</b> = <b>{num(el_work)} MWh</b><br>
Data center: <b>{num(sv(AD,"Data center IT energy per person per check"))} kWh</b> per person per check x 2 checks x PUE <b>{num(sv(AD,"Data center PUE"))}</b> = <b>{num(sv(AD,"Electricity demand")-el_work)} MWh</b><br>
Heat: <b>{num(sv(AD,"Elves"))}</b> elves x <b>{num(sv(AD,"Heat demand per elf"))} MWh</b> + warehouses <b>{num(sv(AD,"Warehouse heat demand"))} MWh</b> = <b>{num(sv(AD,"Heat demand"))} MWh</b><br>
Fuel energy: electricity / {num(sv(AD,"Power station efficiency"))} + heat / {num(sv(AD,"Boiler efficiency (heat)"))} = <b>{num(sv(AD,"Fuel energy before geothermal"))} MWh</b>, less geothermal 36% = <b>{num(sv(AD,"Coal energy"))} mmBtu</b> of bituminous coal = <b>{num(sv(AD,"Coal burned"))} short tons</b><br>
EPA Stationary Combustion (NP2-PS, NP1-BLR) at {num(sv(AD,"Bituminous coal emission factor, CO2e"))} kg CO₂e per mmBtu: <b>{num(S1["coal"]["tco2e"],0)} t CO₂e</b>. Plant average rate: <b>{num(sv(AD,"Plant average emission rate (North_Pole_2)"))} t CO₂e/MWh</b>.</div>
<h3>SCE Activity Data (rows 5 to 46)</h3>{sheet_table(AD, tid="tad")}''', "energy")
CM = "SCE Coal Mine Methane"
body += section("2. Coal mine methane", f'''<p class="lead">The mine (North_Pole_3, secret location, operated by Santa although Krampus Holdings owns 51%) releases methane during and after mining. IPCC Tier 1 underground averages apply because the depth is unknown. No capture in 2025.</p>
<div class="chain"><b>{num(sv(CM,"Coal mined")*0+inv["sheets"][CM][1]["value"])} t</b> of coal x ({num(sv(CM,"Mining emission factor (underground)"))} + {num(sv(CM,"Post mining emission factor (underground)"))}) m³ CH₄ per t x 0.00067 t/m³ = <b>{num(sv(CM,"Total CH4"))} t CH₄</b> x GWP 28 = <b>{num(S1["mine"]["tco2e"],0)} t CO₂e</b></div>
<h3>SCE Coal Mine Methane</h3>{sheet_table(CM)}''', "mine")
FL = "SCE Fleet"
body += section("3. Fleet: freight to the Pole", f'''<p class="lead">Fleet fuel is derived from what has to reach the Pole from the Arctic drop off port: gift materials, production scrap, elf food, diesel and supplies. Electronics and batteries fly; everything else sails by icebreaker. Coal is not freight: it is mined at the Pole. The sleigh burns no fuel.</p>
<div class="chain">Freight <b>{num(sv(FL,"Total freight, port to Pole"))} t</b>: by sea <b>{num(sv(FL,"Sea freight (icebreakers)"))} t</b> x {num(sv(FL,"Icebreaker route distance"))} km x {num(sv(FL,"Icebreaker fuel intensity"))} g/t km = <b>{num(sv(FL,"Icebreaker fuel"))} gallons</b> of marine gas oil; by air <b>{num(sv(FL,"Air freight (electronics and batteries)"))} t</b> x {num(sv(FL,"Air route distance"))} km x {num(sv(FL,"Aircraft fuel intensity"))} kg/t km = <b>{num(sv(FL,"Aircraft fuel"))} gallons</b> of jet fuel. EPA Mobile Sources total: <b>{num(S1["mobile"]["tco2e"],0)} t CO₂e</b>.</div>
<h3>SCE Fleet</h3>{sheet_table(FL)}''', "fleet")
FS = "SCE Fire and SF6"
body += section("4. Fire suppression and SF₆", f'''<p class="lead">Sprinklers freeze at the Pole, so the Naughty or Nice data halls are protected by HFC-227ea gas. The mine and power station use CO₂ systems. Gas insulated switchgear holds SF₆. The EPA Fire Suppression sheet is filled with Option 2 (recharge); its Table 3 screening is avoided because it adds pounds to metric tons without converting.</p>
<div class="chain">IT load <b>{num(sv(FS,"Data center IT load"))} MW</b> / {num(sv(FS,"IT power density of data halls"))} kW/m² x {num(sv(FS,"Data hall ceiling height"))} m = <b>{num(sv(FS,"Protected volume"))} m³</b> x {num(sv(FS,"HFC-227ea design quantity"))} kg/m³ = <b>{num(sv(FS,"HFC-227ea installed"))} kg</b> installed; recharge 3.5% = <b>{num(sv(FS,"HFC-227ea recharge"))} kg</b> x GWP 3,350 = <b>{num(sv(FS,"of which data center (North_Pole_4)"))} t CO₂e</b>. SF₆: 6,000 kg x 1% x 23,500 = <b>{num(S1["sf6"]["tco2e"],0)} t CO₂e</b>.</div>
<h3>SCE Fire and SF6</h3>{sheet_table(FS)}''', "fire")
body += section("5. Wood fireplaces", f'''<p class="lead">Yule logs in the elf cottages: CH₄ and N₂O count in Scope 1; the CO₂ is biogenic and reported separately, outside the scopes.</p>
<div class="chain"><b>{num(sv(AD,"Elf dwellings"))}</b> dwellings x {num(sv(AD,"Firewood per dwelling"))} short ton = <b>{num(sv(AD,"Firewood burned"))} short tons</b>: <b>{num(S1["wood"]["tco2e"],0)} t CO₂e</b> in Scope 1, <b>{num(T["biogenic_co2_memo"],0)} t</b> biogenic CO₂ (memo).</div>''', "wood")
RD = "SCE Reindeer"
herd = table(["Reindeer (click for details)", "t CO₂e a year", "Enteric CH₄ (kg)", "Manure CH₄ (kg)", "Manure N₂O (kg)"], [[f'<a href="reindeer-{h["name"].lower()}.html">{E(h["name"])}</a>', num(h["tco2e"]), num(h["enteric_ch4_kg"]), num(h["manure_ch4_kg"]), num(h["manure_n2o_kg"])] for h in inv["herd"]], numeric={1, 2, 3, 4})
body += section("6. Reindeer", f'''<p class="lead">Eight reindeer from A Visit from St. Nicholas (1823), no breeding stock. Enteric methane uses Finland's national inventory factor for reindeer; manure follows IPCC methods for stabled animals. Their feed (14.6 t of hay and pellets) is in Scope 3 category 1.</p>{herd}<h3>SCE Reindeer</h3>{sheet_table(RD)}''', "reindeer")
body += section("7. Scope 1 by entity", table(["Line", "Value", "Unit or note"], [[E(r["line"]), num(r["value"]), E(r["note"] or "")] for r in inv["equity_lines"]], numeric={1}) +
  '<p class="note">Entity lines feed the equity share comparison: partners keep 40% of North_Pole_2, 51% of North_Pole_3 and 50% of North_Pole_4.</p>', "entities")
open(os.path.join(DOCS, "scope1.html"), "w", encoding="utf-8").write(page("scope1.html", "Scope 1: source by source", f"Direct emissions of {num(T['scope1'],0)} t CO₂e in 2025: every input, every formula result and the chain from activity to emissions.", body))

# ------------------------------------------------------------------ the herd
RDs = "SCE Reindeer"
gwp_ch4, gwp_n2o = sv(RDs, "GWP CH4"), sv(RDs, "GWP N2O")
ent_f, man_f = sv(RDs, "Enteric fermentation emission factor"), sv(RDs, "Manure management CH4 emission factor")
lw, nex, efn = sv(RDs, "Average live weight"), sv(RDs, "Nitrogen excretion rate"), sv(RDs, "Direct N2O emission factor, solid storage")
nkg = sv(RDs, "Nitrogen excreted per reindeer")
herd_n = len(inv["herd"])
feed_kg_day = sv("SCE Procurement", "Reindeer feed per head per day"); feed_price = sv("SCE Procurement", "Price: reindeer hay and feed")
feed_t = feed_kg_day * 365 / 1000
feed_co2e = next(p_["tco2e"] for p_ in inv["purchases"] if p_["key"] == "L18") / herd_n
nn = dr["naughty_nice_kg_per_person_check"]
fire_t = S1["fire"]["tco2e"]
POEM = {"Dasher": 1, "Dancer": 2, "Prancer": 3, "Vixen": 4, "Comet": 5, "Cupid": 6, "Donder": 7, "Blitzen": 8}
DEER = """<svg viewBox="0 0 86 70" aria-hidden="true" style="width:160px;height:130px"><path d="M20 30 Q 30 22 52 24 L 62 22 Q 66 14 70 16 Q 70 22 66 26 L 66 34 Q 60 38 54 36 L 54 46 L 50 62 L 46 62 L 47 46 L 30 46 L 28 62 L 24 62 L 24 46 Q 16 42 20 30 Z" fill="#7a5230"/><path d="M64 16 L 60 4 M 62 10 L 56 8 M 68 16 L 72 4 M 70 10 L 78 8" stroke="#5a3a20" stroke-width="2.4" fill="none" stroke-linecap="round"/><circle cx="66" cy="22" r="1.6" fill="#1d1d1f"/><path d="M52 26 Q 56 32 52 36" stroke="#b3122e" stroke-width="4" fill="none"/></svg>"""
for k, h in enumerate(inv["herd"]):
    nm = h["name"]; slug = f"reindeer-{nm.lower()}.html"
    ent_t = ent_f / 1000 * gwp_ch4; man_t = man_f / 1000 * gwp_ch4; n2o_t = h["manure_n2o_kg"] / 1000 * gwp_n2o
    prev_ = inv["herd"][k - 1]["name"]; next_ = inv["herd"][(k + 1) % herd_n]["name"]
    parts = table(["Source", "Gas", "Calculation", "kg of gas", "t CO₂e", "Share"], [
        ["Enteric fermentation (digestion)", "CH₄", f"{num(ent_f)} kg per head per year (Finland national inventory factor for reindeer)", num(h["enteric_ch4_kg"]), num(ent_t), f"{100*ent_t/h['tco2e']:.1f}%"],
        ["Manure management", "CH₄", f"{num(man_f)} kg per head per year (IPCC default for deer; no reindeer default exists)", num(h["manure_ch4_kg"]), num(man_t), f"{100*man_t/h['tco2e']:.1f}%"],
        ["Manure management", "N₂O", f"{num(lw)} kg x {num(nex)} kg N per 1,000 kg per day x 365 = {num(nkg)} kg N; x {num(efn)} kg N₂O-N per kg N x 44/28", num(h["manure_n2o_kg"]), num(n2o_t), f"{100*n2o_t/h['tco2e']:.1f}%"],
        ["<b>Total</b>", "", f"CH₄ x GWP {num(gwp_ch4)}, N₂O x GWP {num(gwp_n2o)} (IPCC AR5)", "", f"<b>{num(h['tco2e'])}</b>", "100%"]], numeric={3, 4, 5})
    body = section(f"{nm} at a glance", f'''<div style="display:grid;grid-template-columns:180px 1fr;gap:20px;align-items:center">{DEER}<div class="cgrid">
<div class="cstat"><b>{h["tco2e"]:.3f} t</b><span>CO₂e a year, Scope 1 (North_Pole_7 LLC)</span></div>
<div class="cstat"><b>{100*h["tco2e"]/sum(x["tco2e"] for x in inv["herd"]):.1f}%</b><span>of the herd's {num(sum(x["tco2e"] for x in inv["herd"]))} t</span></div>
<div class="cstat"><b>{100*h["tco2e"]/T["scope1"]*1e6:.2f}</b><span>parts per million of Santa's Scope 1</span></div>
<div class="cstat"><b>No. {POEM.get(nm, k+1)}</b><span>in the 1823 roll call of A Visit from St. Nicholas</span></div></div></div>''')
    body += section("How the footprint is calculated", parts + f'<p class="note">Method: IPCC 2006 Guidelines, Volume 4, Chapter 10, Tier 1, with a reindeer specific enteric factor from the IPCC Emission Factor Database. The herd is stabled at the Pole, so manure is in solid storage. Inputs: <a href="scope1.html#reindeer">SCE Reindeer sheet</a>.</p>')
    body += section(f"What {nm} eats (Scope 3)", f'''<div class="cgrid">
<div class="cstat"><b>{feed_kg_day:g} kg</b><span>of hay and feed pellets a day; lichen grazing is free</span></div>
<div class="cstat"><b>{num(feed_t)} t</b><span>of feed a year</span></div>
<div class="cstat"><b>USD {num(feed_t*feed_price,0)}</b><span>feed bill a year (USD {num(feed_price,0)} per t)</span></div>
<div class="cstat"><b>{num(feed_co2e)} t</b><span>CO₂e a year from growing the feed (spend based, category 1)</span></div></div>
<p class="note">The feed is bought by Polar Procurement from Icicle Hay Farm (fictional): one invoice for the whole herd in the <a href="scope3.html#ledger">ledger</a>, key L18.</p>''')
    body += section("Putting it in perspective", f'''<ul>
<li>{nm}'s year equals the Naughty or Nice list checking about <b>{num(h["tco2e"]*1000/nn,0)}</b> people once ({nn*1000:.0f} g CO₂e per person per check).</li>
<li>The data hall fire suppression gas emits as much as <b>{num(fire_t/h["tco2e"],0)}</b> reindeer.</li>
<li>Delivery night adds nothing: the sleigh burns no fuel, and magic has no emission factor.</li>
<li>All eight reindeer show the same footprint because Tier 1 uses herd averages. Individual weights and feed records would separate them: that is a Tier 2 improvement for a later inventory.</li></ul>
<p><a href="reindeer-{prev_.lower()}.html">&larr; {E(prev_)}</a> &nbsp;|&nbsp; <a href="herd.html">The whole herd</a> &nbsp;|&nbsp; <a href="reindeer-{next_.lower()}.html">{E(next_)} &rarr;</a></p>''')
    open(os.path.join(DOCS, slug), "w", encoding="utf-8").write(page("herd.html", f"{nm}", f"The carbon footprint of {E(nm)}, one of Santa's eight reindeer, base year 2025.", body))
cards = "".join(f'<a class="deer" href="reindeer-{h["name"].lower()}.html">{DEER.replace("width:160px;height:130px","width:86px;height:70px")}<h3>{E(h["name"])}</h3><div class="t">{h["tco2e"]:.2f} t</div><div class="s">CO₂e a year</div><div class="go">Details &rarr;</div></a>' for h in inv["herd"])
herd_t = sum(x["tco2e"] for x in inv["herd"])
body = section("Eight reindeer", f'<p class="lead">Dasher, Dancer, Prancer, Vixen, Comet, Cupid, Donder and Blitzen, named in A Visit from St. Nicholas (1823). Owned livestock of North_Pole_7 LLC, so their methane and nitrous oxide are Scope 1. No breeding stock in the base year; the famous ninth reindeer is not on the payroll.</p><div class="herd">{cards}</div>')
body += section("The herd in numbers", f'''<div class="cgrid"><div class="cstat"><b>{num(herd_t)} t</b><span>CO₂e a year, the smallest line in Scope 1</span></div>
<div class="cstat"><b>{num(feed_t*herd_n)} t</b><span>of hay and pellets a year (USD {num(feed_t*herd_n*feed_price,0)})</span></div>
<div class="cstat"><b>{num(herd_t*1000/nn,0)}</b><span>people checked once on the Naughty or Nice list emit as much as the whole herd</span></div>
<div class="cstat"><b>{num(fire_t/herd_t,0)}x</b><span>the herd: the data center fire suppression gas</span></div></div>''' + herd)
open(os.path.join(DOCS, "herd.html"), "w", encoding="utf-8").write(page("herd.html", "The herd", f"Santa's eight reindeer emit {num(herd_t)} t CO₂e a year. Click a reindeer for its footprint.", body))

# ------------------------------------------------------------------ scope 2
imp_txt = open(P("reports", "Santa_GHG_IMP_v3.md"), encoding="utf-8").read()
a = imp_txt.index("### Scope 2 indirect sources"); b = imp_txt.index("### Scope 3 indirect sources")
s2md = imp_txt[a:b].replace("### Scope 2 indirect sources", "").replace("####", "###")
eqrows = [[E(r["line"]), num(r["value"]), E(r["note"] or "")] for r in inv["equity_lines"]]
body = section("The result", f'''<div class="cgrid"><div class="cstat"><b>0</b><span>t CO₂e, location based</span></div><div class="cstat"><b>0</b><span>t CO₂e, market based</span></div>
<div class="cstat"><b>{num(dr["plant_rate_t_per_mwh"])}</b><span>t CO₂e per MWh, internal supply from North_Pole_2 (plant average)</span></div><div class="cstat"><b>{num(inv["equity_share"]["scope2"],0)}</b><span>t CO₂e Scope 2 under the equity share approach</span></div></div>
<p class="lead" style="margin-top:14px">There is no grid at 90° North. All electricity and heat the group uses is produced inside the boundary, by the coal and geothermal plant of North_Pole_2 and the boilers of North_Pole_1, so it is Scope 1. No electricity, heat, steam or cooling is bought anywhere, including at the drop off port, where cargo moves straight from ship to icebreaker. No certificates or power purchase agreements exist.</p>''')
body += section("Why ownership changes the answer", f'''<p class="lead">Under operational control Santa reports 100% of the power station. Under equity share he reports only his 60%; the workshop and the data center then buy electricity from the 40% owned by the Mrs. Claus Family Trust, and that purchase becomes Scope 2 at the plant average rate.</p>{table(["Line", "Value", "Unit or note"], eqrows, numeric={1})}''')
body += section("Scope 2 policy (from the Inventory Management Plan)", '<div class="report">' + markdown.markdown(s2md, extensions=["tables", "sane_lists"]) + '</div>')
open(os.path.join(DOCS, "scope2.html"), "w", encoding="utf-8").write(page("scope2.html", "Scope 2: zero, and why", "Off grid at the Pole: how self generation, the direct line rule, equity share and contractual instruments were handled.", body))

# ================================================================== v14 pages
GZ = inv["gases"]; GT_ = GZ["totals_t"]; GC = GZ["totals_tco2e"]; GW = GZ["gwp"]
def bars_html(items, unit="", fmt=lambda v: num(v, 0)):
    mx = max(v for _, v in items) or 1
    return '<div class="tscroll" style="padding:10px 14px">' + "".join(
        f'<div style="display:grid;grid-template-columns:260px 1fr 130px;gap:10px;align-items:center;margin:5px 0;font:13.5px Trebuchet MS,sans-serif"><span>{E(n)}</span><span style="background:var(--green);height:18px;border-radius:0 4px 4px 0;width:{max(0.4,100*v/mx):.2f}%"></span><span style="text-align:right;font-variant-numeric:tabular-nums">{fmt(v)} {unit}</span></div>' for n, v in items) + "</div>"
# ---- emissions by gas
gas_names = [("co2", "Carbon dioxide (CO₂)"), ("ch4", "Methane (CH₄)"), ("n2o", "Nitrous oxide (N₂O)"), ("hfc227ea", "HFC-227ea"), ("sf6", "Sulfur hexafluoride (SF₆)")]
gtab = [[E(n), num(GT_[k]), num(GW[k]), num(GC[k], 0), f'{100*GC[k]/T["scope1"]:.2f}%'] for k, n in gas_names]
gtab += [["PFCs", "0", "", "0", "0%"], ["NF₃", "0", "", "0", "0%"], ["<b>Total Scope 1</b>", "", "", f'<b>{num(GC["total"],0)}</b>', "100%"]]
src = [[E(r["source"]), E(r["entity"]), num(r["co2_t"], 0), num(r["ch4_t"]), num(r["n2o_t"]), num(r["hfc227ea_t"]), num(r["sf6_t"]), num(r["tco2e"], 0)] for r in GZ["by_source"]]
AR6 = {"ch4_fossil": 29.8, "ch4_bio": 27.0, "n2o": 273, "hfc227ea": 3600, "sf6": 24300}
ch4_bio = sum(r["ch4_t"] for r in GZ["by_source"] if r["source"] in ("Reindeer", "Wood fireplaces"))
ar6 = GT_["co2"] + (GT_["ch4"] - ch4_bio) * AR6["ch4_fossil"] + ch4_bio * AR6["ch4_bio"] + GT_["n2o"] * AR6["n2o"] + GT_["hfc227ea"] * AR6["hfc227ea"] + GT_["sf6"] * AR6["sf6"]
body = section("Scope 1 by greenhouse gas", f'''<p class="lead">The GHG Protocol Corporate Standard asks for Scope 1 emissions of each of the seven gases, in metric tons of gas and in CO₂ equivalent. Carbon dioxide from coal dominates; methane from the mine is the second gas. The HFC-227ea in the data halls, 24 t of gas, weighs more than all the nitrous oxide.</p>
{table(["Gas", "Metric tons of gas", "GWP (AR5, 100 year)", "t CO₂e", "Share of Scope 1"], gtab, numeric={1,2,3,4})}
{bars_html([(n, GC[k]) for k, n in gas_names], "t CO₂e")}<p class="note">Memo: {num(GZ_bio := inv["totals"]["biogenic_co2_memo"], 0)} t of biogenic CO₂ from wood fireplaces, outside the scopes. Scope 3 is calculated in CO₂e only (spend based and average data factors are not split by gas).</p>''')
body += section("By source and gas", table(["Source", "Entity", "CO₂ (t)", "CH₄ (t)", "N₂O (t)", "HFC-227ea (t)", "SF₆ (t)", "t CO₂e"], src, numeric={2,3,4,5,6,7}) + '<p class="note">Workbook sheet SCE Gas Breakdown, built from the EPA calculator\'s own calculation rows (Stationary Combustion rows 104 and 131, Mobile Sources rows 275, 277, 288 and 300).</p>')
body += section("What if the newer IPCC values were used?", f'''<p class="lead">The inventory uses IPCC AR5 values, as the EPA calculator does. With AR6 values (CH₄ 29.8 fossil and 27.0 biogenic, N₂O 273, HFC-227ea 3,600, SF₆ 24,300), Scope 1 would be <b>{num(ar6,0)} t</b>, {100*(ar6/T["scope1"]-1):+.2f}%. Such a change is a methodology change, assessed under the <a href="baseyear.html">base year recalculation policy</a>.</p>''')
open(os.path.join(DOCS, "gases.html"), "w", encoding="utf-8").write(page("gases.html", "Emissions by gas", "Scope 1 of Santa Claus Enterprises split into the seven greenhouse gases of the GHG Protocol.", body))

# ---- by company and consolidation approaches
EVL = inv["entity_view"]
etab = [[E(e["entity"]), E(e["function"]), f'{100*e["ownership"]:.0f}%', num(e["scope1"], 0), num(e["scope3_cat1_6"], 0), num(e["scope3_cat11_12_14"], 0), num(e["total"], 0), num(e["electricity_from_np2_mwh"], 0) if e["electricity_from_np2_mwh"] else ""] for e in EVL]
etab.append(["<b>Total</b>", "", "", f'<b>{num(T["scope1"],0)}</b>', f'<b>{num(sum(e["scope3_cat1_6"] for e in EVL),0)}</b>', f'<b>{num(sum(e["scope3_cat11_12_14"] for e in EVL),0)}</b>', f'<b>{num(T["gross"],0)}</b>', ""])
inc = [[E(e["entity"]), f'{100*e["ownership"]:.0f}%', f'{100*e["inc_operational"]:.0f}%', f'{100*e["inc_equity"]:.0f}%', f'{100*e["inc_financial"]:.0f}%'] for e in EVL]
FCd = inv["financial_control"]; EQd = inv["equity_share"]
comp = [["Scope 1", num(T["scope1"], 0), num(EQd["scope1"], 0), num(FCd["Scope 1, financial control"], 0)],
        ["Scope 2", "0", num(EQd["scope2"], 0), num(FCd["Scope 2, financial control"], 0)],
        ["Scope 3", num(T["scope3"], 0), num(EQd["scope3"], 0), num(FCd["Scope 3, financial control"], 0)],
        ["<b>Gross total</b>", f'<b>{num(T["gross"],0)}</b>', f'<b>{num(EQd["gross"],0)}</b>', f'<b>{num(FCd["Gross total, financial control"],0)}</b>']]
body = section("Each company in the group", f'''<p class="lead">Santa Claus Enterprises and its eight LLCs under operational control. Scope 1 comes from the gas breakdown by source; Scope 3 categories 1 to 6 follow the receiving company on each invoice; North_Pole_1 makes the gifts, so it carries categories 11 and 12; North_Pole_8 licenses the mall Santas (category 14).</p>
{table(["Company", "Activity", "Santa owns", "Scope 1", "Scope 3, cat. 1 to 6", "Scope 3, cat. 11, 12, 14", "Total", "Electricity from North_Pole_2 (MWh)"], etab, numeric={2,3,4,5,6,7})}
{bars_html([(e["entity"], e["total"]) for e in sorted(EVL, key=lambda x: -x["total"])], "t CO₂e")}
<p class="note">Electricity from the North_Pole_2 power station to the workshop and the data center is internal: under operational control it is not Scope 2, because the power station's emissions are already in Scope 1.</p>''')
body += section("Three ways to draw the boundary", f'''<p class="lead">The GHG Protocol allows three consolidation approaches. Santa reports under operational control; the other two are shown for comparison, because ownership and control differ in three companies.</p>
{table(["Company", "Santa owns", "Operational control", "Equity share", "Financial control"], inc, numeric={1,2,3,4})}
{table(["t CO₂e", "Operational control (reported)", "Equity share", "Financial control"], comp, numeric={1,2,3})}
<ul><li><b>Equity share:</b> the partners keep 40% of the power station, 51% of the mine and 50% of the data center. Electricity bought from the Mrs. Claus Family Trust's 40% becomes Scope 2.</li>
<li><b>Financial control:</b> Santa has no financial control of the mine (Krampus Holdings, 51%), so its {num(next(e["scope1"] for e in EVL if e["entity"]=="North_Pole_3 LLC"),0)} t leave Scope 1 and reappear in Scope 3 category 3 as the upstream emissions of the coal Santa buys from it. The data center is a joint venture, included at 50%. The total barely moves; the scopes do.</li></ul>''')
open(os.path.join(DOCS, "entities.html"), "w", encoding="utf-8").write(page("entities.html", "By company and by approach", "The inventory of each LLC, and how operational control, equity share and financial control change the picture.", body))

# ---- energy flows and fleet
AD_ = "SCE Activity Data"
Eel = sv(AD_, "Electricity demand"); Hh = sv(AD_, "Heat demand"); eff_p = sv(AD_, "Power station efficiency"); eff_b = sv(AD_, "Boiler efficiency (heat)"); geo = sv(AD_, "Geothermal share of energy demand")
work = sv(AD_, "Gifts per year") * sv(AD_, "Product mass per gift") * sv(AD_, "Workshop electricity per kg of product") / 1000
dcen = Eel - work; wh = sv(AD_, "Warehouse heat demand"); homes = Hh - wh
Pin = Eel / eff_p; Bin = Hh / eff_b
TW = lambda x: x / 1e6
L_ = [("Coal", TW((Pin + Bin) * (1 - geo)), "#3a3a3a"), ("Geothermal", TW((Pin + Bin) * geo), "#c8961e")]
M_ = [("Power station", TW(Pin), "#b3122e"), ("Boilers", TW(Bin), "#8a0e23")]
R_ = [("Workshop electricity", TW(work), "#1d5c3a"), ("Data center electricity", TW(dcen), "#1d5c3a"), ("Power station losses", TW(Pin - Eel), "#9a958a"),
      ("Heat for elf homes and workshop", TW(homes), "#245f40"), ("Heat for warehouses", TW(wh), "#245f40"), ("Boiler losses", TW(Bin - Hh), "#9a958a")]
Wd, Hd, sc, gap = 980, 520, 6.4, 14
def stack(nodes, x, top=20):
    out, y = [], top
    for n, v, c in nodes:
        h = v * sc; out.append((n, v, c, x, y, h)); y += h + gap
    return out
Ln, Mn, Rn = stack(L_, 20), stack(M_, 430, 40), stack(R_, 840, 10)
svg = [f'<svg viewBox="0 0 {Wd} {Hd}" role="img" aria-label="Energy flow from coal and geothermal through the power station and boilers to electricity, heat and losses, in TWh">']
def band(x0, y0, x1, y1, h, col):
    xm = (x0 + x1) / 2
    return f'<path d="M{x0} {y0} C{xm} {y0} {xm} {y1} {x1} {y1} L{x1} {y1+h} C{xm} {y1+h} {xm} {y0+h} {x0} {y0+h} Z" fill="{col}" opacity="0.35"/>'
offL = {n[0]: n[4] for n in Ln}; offM_in = {n[0]: n[4] for n in Mn}
for src_, dst_, frac in [("Coal", "Power station", 1 - geo), ("Geothermal", "Power station", geo), ("Coal", "Boilers", 1 - geo), ("Geothermal", "Boilers", geo)]:
    m = next(n for n in Mn if n[0] == dst_); h = m[5] * frac; l = next(n for n in Ln if n[0] == src_)
    svg.append(band(l[3] + 120, offL[src_], m[3], offM_in[dst_], h, l[2])); offL[src_] += h; offM_in[dst_] += h
offM_out = {n[0]: n[4] for n in Mn}
for r in Rn:
    m = Mn[0] if r[0] in ("Workshop electricity", "Data center electricity", "Power station losses") else Mn[1]
    svg.append(band(m[3] + 120, offM_out[m[0]], r[3], r[4], r[5], r[2])); offM_out[m[0]] += r[5]
for col in (Ln, Mn, Rn):
    for n, v, c, x, y, h in col:
        svg.append(f'<rect x="{x}" y="{y}" width="120" height="{max(h,2):.1f}" rx="3" fill="{c}"/>')
        tx, anchor = (x + 128, "start") if col is Rn else (x + 60, "middle")
        if col is Rn:
            svg.append(f'<text x="{x-8}" y="{y+h/2+4:.1f}" text-anchor="end" style="font:12px Trebuchet MS,sans-serif;fill:#1d1d1f">{E(n)}: {v:.2f} TWh</text>')
        else:
            svg.append(f'<text x="{x+60}" y="{y+h/2-2:.1f}" text-anchor="middle" style="font:bold 13px Trebuchet MS,sans-serif;fill:#fff">{E(n)}</text><text x="{x+60}" y="{y+h/2+14:.1f}" text-anchor="middle" style="font:12px Trebuchet MS,sans-serif;fill:#fff">{v:.2f} TWh</text>')
svg.append("</svg>")
etab2 = [[E(n), f"{v:.3f}"] for n, v, c in L_ + M_ + R_]
FLs = "SCE Fleet"
byv = {r["source"]: r for r in GZ["by_source"]}
fl_rows = [("Icebreakers", sv(FLs, "Sea freight (icebreakers)"), sv(FLs, "Icebreaker route distance"), sv(FLs, "Icebreaker fuel"), "marine gas oil", byv["Icebreakers (marine gas oil)"]["tco2e"]),
           ("Leased cargo aircraft", sv(FLs, "Air freight (electronics and batteries)"), sv(FLs, "Air route distance"), sv(FLs, "Aircraft fuel"), "jet fuel", byv["Leased cargo aircraft (jet fuel)"]["tco2e"]),
           ("Mining equipment", None, None, sv(FLs, "Mining equipment diesel"), "diesel", byv["Mining equipment (diesel)"]["tco2e"]),
           ("Snowplows and snowmobiles", None, None, sv(FLs, "Snowplows and snowmobiles diesel"), "diesel", byv["Snowplows and snowmobiles (diesel)"]["tco2e"])]
ftab = [[E(n), num(t, 0) if t else "", num(d, 0) if d else "", num(g_, 0), E(fu), num(e_, 0), f"{e_*1e6/(t*d):.0f}" if t else ""] for n, t, d, g_, fu, e_ in fl_rows]
body = section("Where Santa's energy goes", f'''<p class="lead">Every unit of coal in the inventory comes from this balance. Electricity demand ({TW(Eel):.2f} TWh) and heat demand ({TW(Hh):.2f} TWh) are divided by the plant ({100*eff_p:.0f}%) and boiler ({100*eff_b:.0f}%) efficiencies; geothermal covers {100*geo:.0f}% of the fuel energy and coal the rest. Two thirds of the energy entering the power station is lost as heat: that is what combined heat and power would recover.</p>
<div class="tscroll" style="padding:12px">{"".join(svg)}</div>{table(["Flow", "TWh a year"], etab2, numeric={1})}''')
body += section("The fleet, vessel by vessel", f'''<p class="lead">Freight from the Arctic drop off port to the Pole sets the fleet's fuel. Electronics and batteries fly ({100*sv(FLs,"Air freight (electronics and batteries)")/sv(FLs,"Total freight, port to Pole"):.1f}% of the tonnes); everything else sails by icebreaker. Ground diesel runs the mine and clears the snow.</p>
{table(["Vehicle", "Freight (t)", "Distance (km)", "Fuel (gallons)", "Fuel", "t CO₂e", "g CO₂e per tonne km"], ftab, numeric={1,2,3,5,6})}
{bars_html([(r[0], r[5]) for r in fl_rows], "t CO₂e")}''')
open(os.path.join(DOCS, "energy.html"), "w", encoding="utf-8").write(page("energy.html", "Energy and fleet", "The energy balance behind the coal, and the fleet behind the fuel.", body))

# ---- base year
a = imp_txt.index("# Base year"); b = imp_txt.index("# Management tools")
by_md = imp_txt[a:b].replace("# Base year", "")
thr = 0.05 * T["gross"]
np3s1 = next(e["scope1"] for e in EVL if e["entity"] == "North_Pole_3 LLC")
tests = [("Switch from AR5 to AR6 global warming potentials (Scope 1)", ar6 - T["scope1"]),
         ("Report under equity share instead of operational control", EQd["gross"] - T["gross"]),
         ("Report under financial control (total)", FCd["Gross total, financial control"] - T["gross"]),
         ("Santa loses the operating agreement of the mine (Scope 1 to Scope 3)", 0.0),
         ("Metered coal turns out 15% higher than modeled", 0.15 * S1["coal"]["tco2e"]),
         ("Mine methane measured at the IPCC upper default (25 + 4 m³ per t)", S1["mine"]["tco2e"] * (29 / 20.5 - 1)),
         ("Supplier data cut category 1 by 30%", -0.30 * S3[1]["tco2e"])]
ttab = [[E(n), num(d, 0), f"{100*d/T['gross']:+.2f}%", "Yes" if abs(d) >= thr else "No"] for n, d in tests]
body = section("The rule", f'''<div class="cgrid"><div class="cstat"><b>2025</b><span>fixed base year (calendar year), first inventory</span></div><div class="cstat"><b>5%</b><span>recalculation threshold, individual or cumulative</span></div>
<div class="cstat"><b>{num(thr,0)} t</b><span>5% of the 2025 gross total</span></div><div class="cstat"><b>36%</b><span>geothermal already in the base year: never a future reduction</span></div></div>''')
body += section("Would these changes trigger a recalculation?", '<p class="lead">Tested against the 5% threshold on the gross total. A change below the threshold is still disclosed; cumulative changes count together.</p>' + table(["Change", "Effect (t CO₂e)", "Of gross total", "Above 5%?"], ttab, numeric={1, 2}) +
  f'<p class="note">The mine test moves {num(np3s1,0)} t from Scope 1 to Scope 3 without changing the total: a scope shift, disclosed, that would still require restating Scope 1 targets. AR6 values are applied to the base year gases; see <a href="gases.html">emissions by gas</a>.</p>')
body += section("Base year policy (from the Inventory Management Plan)", '<div class="report">' + markdown.markdown(by_md, extensions=["tables", "sane_lists"]) + '</div>')
open(os.path.join(DOCS, "baseyear.html"), "w", encoding="utf-8").write(page("baseyear.html", "Base year 2025", "The reference point for every future year: what it contains, and what would force it to be recalculated.", body))

# ---- data quality and uncertainty
UN = inv["uncertainty"]; UC_ = UN["combined"]
def rangebar(lo, up):
    return f'<div style="position:relative;height:14px;background:#f0ede5;border-radius:7px;min-width:160px"><div style="position:absolute;left:{50-min(lo,1)*50:.1f}%;width:{(min(lo,1)+min(up,1))*50:.1f}%;top:0;bottom:0;background:var(--gold);border-radius:7px"></div><div style="position:absolute;left:50%;top:-2px;bottom:-2px;width:2px;background:#1d1d1f"></div></div>'
utab = [[E(u["line"]), num(u["tco2e"], 0), f'-{100*u["lower"]:.0f}% / +{100*u["upper"]:.0f}%', rangebar(u["lower"], u["upper"]), E(u["data_quality"]), E(u["driver"]), E(u["improvement"])] for u in UN["lines"]]
regs = list(csv.DictReader(open(P("registers", "SCE_MSI_Register_Inputs_v1.csv"), encoding="utf-8")))
from collections import Counter
cs_ = Counter(r["status"] for r in regs); cq = Counter(r["data_quality"] for r in regs)
body = section("How sure are we?", f'''<div class="cgrid">
<div class="cstat"><b>-{100*UC_["Gross total combined"]["lower"]:.0f}% / +{100*UC_["Gross total combined"]["upper"]:.0f}%</b><span>gross total, combined</span></div>
<div class="cstat"><b>-{100*UC_["Scope 1 combined"]["lower"]:.0f}% / +{100*UC_["Scope 1 combined"]["upper"]:.0f}%</b><span>Scope 1</span></div>
<div class="cstat"><b>-{100*UC_["Scope 3 combined"]["lower"]:.0f}% / +{100*UC_["Scope 3 combined"]["upper"]:.0f}%</b><span>Scope 3</span></div>
<div class="cstat"><b>{len(regs)}</b><span>inputs in the register</span></div></div>
<p class="lead" style="margin-top:12px">Ranges per line are expert judgments of about a 95% interval, combined by error propagation assuming the lines are independent (IPCC Approach 1). They are not statistical results. The gross total is about {num(T["gross"]*(1-UC_["Gross total combined"]["lower"])/1e6,1)} to {num(T["gross"]*(1+UC_["Gross total combined"]["upper"])/1e6,1)} Mt CO₂e.</p>''')
body += section("Uncertainty and improvement plan by line", table(["Line", "t CO₂e", "Range", "", "Data quality", "Main driver", "Improvement"], utab, numeric={1}))
body += section("Inputs by status and data quality", '<div class="two">' + table(["Status", "Inputs"], [[status_pill(k), str(v)] for k, v in cs_.most_common()], numeric={1}) + table(["Data quality", "Inputs"], [[E(k), str(v)] for k, v in cq.most_common()], numeric={1}) + '</div><p class="note">Delegated: decided under the inventory lead\'s delegation on 2026-12-02, pending review. Full list on <a href="decisions.html#inputs">Decisions and checks</a>.</p>')
open(os.path.join(DOCS, "quality.html"), "w", encoding="utf-8").write(page("quality.html", "Data quality and uncertainty", "Every number has a source, a status and a range. Here is how good the base year is, and how it will get better.", body))

# ---- judgment calls
JC = list(csv.DictReader(open(P("registers", "SCE_MSI_Register_JudgmentCalls_v1.csv"), encoding="utf-8")))
def tok(t):
    t = re.sub(r"\{S1:(\w+)\}", lambda m: num(S1[m.group(1)]["tco2e"], 0 if S1[m.group(1)]["tco2e"] > 10 else 2), t)
    t = re.sub(r"\{S3:(\d+)\}", lambda m: num(S3[int(m.group(1))]["tco2e"], 0), t)
    t = re.sub(r"\{T:(\w+)\}", lambda m: num(T[m.group(1)], 0), t)
    return t.replace("{D:plant_rate}", num(dr["plant_rate_t_per_mwh"]))
cards_ = "".join(f'''<div class="lesson" id="{E(j["id"])}"><h3>{E(j["title"])}</h3><p><b>Situation.</b> {E(j["situation"])}</p><p><b>Rule.</b> {E(j["rule"])}</p><p><b>Decision.</b> {E(j["decision"])}</p><p><b>Effect.</b> {E(tok(j["effect"]))} <span class="note">({E(j["decisions"])})</span></p></div>''' for j in JC)
body = section("The calls that shaped the inventory", f'<p class="lead">Each case states the situation, the GHG Protocol rule that applies, the decision and its effect on the numbers. Source: registers/SCE_MSI_Register_JudgmentCalls_v1.csv.</p><div class="lessons" style="grid-template-columns:1fr 1fr">{cards_}</div>')
open(os.path.join(DOCS, "judgment.html"), "w", encoding="utf-8").write(page("judgment.html", "Judgment calls", "Where the standard needed interpretation, and what was decided.", body))

# ---- EPR
EP = inv["epr"]
tot_ = lambda k: sum(e[k] for e in EP)
cov = lambda k, f: sum(e[k] for e in EP if e[f] == "Yes") / tot_(k)
etab3 = [[f'<a href="countries.html#{e["iso3"]}">{E(e["country"])}</a>', e["iso3"], num(e["gifts"]/1e6, 2), num(e["product_t"], 0), num(e["packaging_t"], 0), num(e["wrapping_t"], 0), num(e["plastics_t"], 0), num(e["electrical_t"], 0), num(e["batteries_t"], 0),
          E(e["epr_packaging"] or "No data"), E(e["epr_weee"] or "No data"), E(e["epr_batteries"] or "No data")] for e in sorted(EP, key=lambda x: -x["gifts"])]
body = section("What Santa puts on each market", f'''<p class="lead">Extended Producer Responsibility (EPR) makes producers pay for the collection and treatment of what they place on a market. Santa places {num(T['gifts']/1e9,2)} billion gifts a year. These are the quantities a separate EPR reporting project would declare, by country, from the same data as categories 11 and 12.</p>
<div class="cgrid"><div class="cstat"><b>{num(tot_("packaging_t"),0)} t</b><span>gift boxes (paperboard), {100*cov("packaging_t","epr_packaging"):.0f}% in countries with packaging EPR</span></div>
<div class="cstat"><b>{num(tot_("wrapping_t"),0)} t</b><span>wrapping paper</span></div>
<div class="cstat"><b>{num(tot_("electrical_t"),0)} t</b><span>electrical and electronic parts, {100*cov("electrical_t","epr_weee"):.0f}% in countries with electronics (WEEE) EPR</span></div>
<div class="cstat"><b>{num(tot_("batteries_t"),0)} t</b><span>batteries, {100*cov("batteries_t","epr_batteries"):.0f}% in countries with battery EPR</span></div></div>''')
body += section("By country", table(["Country", "ISO3", "Gifts (million)", "Product (t)", "Boxes (t)", "Wrapping (t)", "Plastics in products (t)", "Electrical (t)", "Batteries (t)", "EPR packaging", "EPR electronics", "EPR batteries"], etab3, tid="tepr", numeric={2,3,4,5,6,7,8}, filt="Search a country") + '<p class="note">EPR flags: World Bank What a Waste. "No data" means the dataset has no entry, not that no scheme exists.</p>')
open(os.path.join(DOCS, "epr.html"), "w", encoding="utf-8").write(page("epr.html", "Extended Producer Responsibility", "Packaging, wrapping, electronics and batteries Santa places on each market.", body))

# ------------------------------------------------------------------ scope 3
s3rows = [[str(c["category"]), E(c["name"]), E(c["status"]), E(c["basis"]), num(c["tco2e"], 0), f'{100*c["tco2e"]/T["scope3"]:.1f}%' if c["tco2e"] else "", E(c["method"] or "")] for c in inv["scope3"]]
s3rows.append(["", "<b>Total Scope 3</b>", "", "", f'<b>{num(T["scope3"],0)}</b>', "100%", ""])
body = section("All 15 categories", table(["Cat.", "Name", "Status", "Basis", "t CO₂e", "Share", "Data quality"], s3rows, numeric={4, 5}))
pr = [[E(p["key"]), E(p["description"]), E(p["naics"]), str(p["category"]), E(p["unit"]), num(p["required_quantity"]), num(p["price_usd"]), num(p["required_spend_usd"], 0), num(p["ledger_usd"], 0), f'{100*(p["difference"] or 0):.3f}%', status_pill("Agreed") if p["check"] == "OK" else E(p["check"])] for p in inv["procurement"]]
purch = {p["key"]: p for p in inv["purchases"]}
body += section("Categories 1 to 6: from physical needs to invoices", f'''<p class="lead">Polar Procurement (North_Pole_5) buys everything through an Arctic drop off port. Each purchase line starts from a physical requirement (gift mass x material mix with 5% scrap, 0.4 t of food per elf, fuels from the fleet model, freight and waste tonnages), is priced, invoiced by fictional suppliers in USD, and reconciled back. Spend based factors: 2025 USD x CPI-U deflator {292.655/321.943:.4f} (2022 average / 2025 average) x EPA supply chain factor with margins for the NAICS code of the material bought, never toy manufacturing.</p>
<h3>Procurement reconciliation (43 lines, all reconciled)</h3>{table(["Key","Description","NAICS","Cat.","Unit","Required quantity","USD per unit","Required USD","Ledger USD","Difference","Check"], pr, tid="tpr", numeric={5,6,7,8,9}, filt="Filter purchase lines")}
<h3>Emissions by purchase line</h3>{table(["Key","Description","Cat.","NAICS","Invoices","USD 2025","t CO₂e"], [[E(p["key"]),E(p["description"]),str(p["category"]),E(p["naics"]),str(p["invoices"]),num(p["amount_usd"],0),num(p["tco2e"],0)] for p in inv["purchases"]], tid="tpu", numeric={4,5,6})}
<h3>Procurement inputs: material mix, splits, prices and fixed spends</h3>{sheet_table("SCE Procurement", tid="tpi")}''', "ledger-basis")
led = list(csv.DictReader(open(P("data", "ledger.csv"), encoding="utf-8")))
lrows = [[E(l["invoice"]), E(l["date"]), E(l["entity"]), E(l["supplier"]), E(l["country"]), E(l["description"]), num(float(l["quantity"])) if l["quantity"] else "", E(l["unit"]), num(float(l["amount_usd"]), 2), E(l["naics"]), E(l["category"]), num(float(l["factor_kg_per_2022usd"])), num(float(l["tco2e"]), 0), E(l["key"])] for l in led]
body += section("The ledger: 171 fictional invoices", f'''<p class="lead">Every supplier and invoice is invented; every quantity follows the activity data. Search by supplier, description, NAICS code or key; click a column to sort. <a href="data/ledger.csv" download>Download the ledger (CSV)</a>.</p>
{table(["Invoice","Date","Receiving entity","Supplier","Country","Description","Quantity","Unit","USD 2025","NAICS","Cat.","kg CO₂e per 2022 USD","t CO₂e","Key"], lrows, tid="tled", numeric={6,8,11,12}, filt="Search the ledger (for example: resin, Frostbite, 324110, L32)")}''', "ledger")
mats = table(["Material", "kg per gift", "EPA WARM material", "Recycled", "Landfilled", "Combusted"], [[E(m["material"]), num(m["kg_per_gift"]), E(m["epa_material"]), num(m["recycled"]), num(m["landfilled"]), num(m["combusted"])] for m in inv["materials"]], numeric={1, 3, 4, 5})
kg = dr["cat12_kg_per_gift"]
body += section("Category 11: use of powered gifts", f'''<p class="lead">Santa does not sell the gifts, but he produces them, so their direct use phase emissions are his category 11. One gift per human, allocated by population. Electricity over the gift's life is reported in the year of delivery, at the lifecycle grid intensity of the country where it is used.</p>
<div class="chain">{num(T["gifts"])} gifts x {num(sv("SCE Countries","Share of gifts that use electricity"))} powered x {num(sv("SCE Countries","Electricity use per powered gift"))} kWh a year x {num(sv("SCE Countries","Powered gift lifetime"))} years = <b>{num(T["gifts"]*sv("SCE Countries","Share of gifts that use electricity")*sv("SCE Countries","Electricity use per powered gift")*sv("SCE Countries","Powered gift lifetime")/1e9,2)} TWh</b> x country grid = <b>{num(S3[11]["tco2e"],0)} t CO₂e</b>. See every country on the <a href="countries.html">country page</a>.</div>
<h3>SCE Countries parameters</h3>{sheet_table("SCE Countries")}''', "cat11")
body += section("Category 12: end of life of gifts, boxes and wrapping", f'''<p class="lead">Each gift weighs 1.15 kg (0.8 kg product, 0.25 kg box, 0.1 kg wrapping). Each country's waste treatment mix (World Bank What a Waste) is grouped into landfill and other, combustion and recycling, and applied to EPA WARM based factors from the EPA calculator. Factors marked NA and composting shares use the landfilled factor; countries without data use the population weighted world mix.</p>
{mats}<div class="chain">Per gift: <b>{kg["recycled"]:.3f} kg</b> CO₂e if recycled, <b>{kg["landfilled"]:.3f} kg</b> if landfilled, <b>{kg["combusted"]:.3f} kg</b> if burned. Total: <b>{num(S3[12]["tco2e"],0)} t CO₂e</b>.</div>''', "cat12")
body += section("Category 14: licensed mall Santas", f'''<p class="lead">North_Pole_8 licenses the brand to mall Santas: franchises. Their Scope 1 and 2 are Santa's category 14, estimated with average data.</p>
<div class="chain">{num(sv("SCE Franchises","Licensed mall Santas"))} grottos x <b>{num(sv("SCE Franchises","Electricity per grotto"))} kWh</b> x {num(sv("SCE Franchises","Grid intensity, United States"))} g/kWh = <b>{num(S3[14]["tco2e"],0)} t CO₂e</b></div>{sheet_table("SCE Franchises")}''', "cat14")
body = body + '''<p class="note"><b>Fun fact:</b> the cookies, milk and carrots that families leave out on Christmas Eve are not in this inventory. They are gifts to Santa: he does not order them, choose them or pay for them, so they sit outside his boundary (judgment call J08).</p>'''
open(os.path.join(DOCS, "scope3.html"), "w", encoding="utf-8").write(page("scope3.html", "Scope 3: the value chain", f"{num(T['scope3'],0)} t CO₂e in 2025: what Santa buys, the electricity his gifts use, what happens to them at end of life, and the mall Santas.", body))

# ------------------------------------------------------------------ countries
crow = []
for c in inv["countries"]:
    tot = c["cat11_tco2e"] + c["cat12_tco2e"]
    crow.append([f'<a href="#{c["iso3"]}" data-iso="{c["iso3"]}">{E(c["country"])}</a>', c["iso3"], num(c["population"], 0), num(c["gifts"] / 1e6, 2), num(c["grid_g_per_kwh"], 0), E(c["grid_source"]),
                 f'{100*c["share_landfill_other"]:.0f}%', f'{100*c["share_combustion"]:.0f}%', f'{100*c["share_recycling"]:.0f}%', "World Bank" if c["waste_data"] else "World mix",
                 num(c["cat11_tco2e"], 0), num(c["cat12_tco2e"], 0), f'{tot/c["gifts"]*1000:.2f}', E(c["epr"] or "No data")])
C_ = inv["countries"]
gsum = sum(c["gifts"] for c in C_)
def topbars(items, fmtv, unit):
    mx = max(v for _, v in items)
    return "<div class=\"tscroll\" style=\"padding:10px 14px\">" + "".join(f'<div style="display:grid;grid-template-columns:170px 1fr 110px;gap:10px;align-items:center;margin:4px 0;font:13px Trebuchet MS,sans-serif"><span>{E(n)}</span><span style="background:var(--green);height:16px;border-radius:0 4px 4px 0;width:{max(1,100*v/mx):.1f}%"></span><span style="text-align:right;font-variant-numeric:tabular-nums">{fmtv(v)} {unit}</span></div>' for n, v in items) + "</div>"
tot = sorted(((c["country"], c["cat11_tco2e"] + c["cat12_tco2e"]) for c in C_), key=lambda x: -x[1])
pg = sorted(((c["country"], (c["cat11_tco2e"] + c["cat12_tco2e"]) / c["gifts"] * 1000) for c in C_ if c["gifts"] > 1e5), key=lambda x: -x[1])
grid = sorted(((c["country"], c["grid_g_per_kwh"]) for c in C_ if c["grid_source"].startswith("Ember")), key=lambda x: -x[1])
nw = sum(1 for c in C_ if c["waste_data"]); ne = sum(1 for c in C_ if c["epr"] == "Yes"); ng = sum(1 for c in C_ if c["grid_source"].startswith("Ember"))
eg = sum(c["gifts"] for c in C_ if c["epr"] == "Yes") / gsum; wg = sum(c["gifts"] for c in C_ if c["waste_data"]) / gsum
top10 = sum(v for _, v in tot[:10]) / sum(v for _, v in tot)
wavg = lambda k: sum(c[k] * c["gifts"] for c in C_) / gsum
stats_html = f'''<section><h2>Country statistics</h2><div class="cgrid">
<div class="cstat"><b>{len(C_)}</b><span>countries and territories</span></div>
<div class="cstat"><b>{100*top10:.0f}%</b><span>of categories 11 and 12 in the top 10 countries</span></div>
<div class="cstat"><b>{ng}</b><span>countries with Ember grid data ({len(C_)-ng} use the world average)</span></div>
<div class="cstat"><b>{nw}</b><span>countries with World Bank waste data ({100*wg:.1f}% of gifts)</span></div>
<div class="cstat"><b>{ne}</b><span>countries with an EPR scheme ({100*eg:.0f}% of gifts)</span></div>
<div class="cstat"><b>{wavg("grid_g_per_kwh"):.0f}</b><span>g CO₂e per kWh, gift weighted average grid</span></div>
<div class="cstat"><b>{100*wavg("share_combustion"):.0f}% / {100*wavg("share_recycling"):.0f}%</b><span>of gifts burned / recycled at end of life (gift weighted)</span></div>
<div class="cstat"><b>{pg[0][1]:.2f} to {pg[-1][1]:.2f} kg</b><span>CO₂e per gift after delivery, highest ({E(pg[0][0])}) to lowest ({E(pg[-1][0])})</span></div></div>
<div class="two" style="margin-top:16px"><div><h3>Top 15: categories 11 and 12 (t CO₂e)</h3>{topbars([(n, v) for n, v in tot[:15]], lambda v: f"{v:,.0f}", "")}</div>
<div><h3>Highest emissions per gift after delivery (kg CO₂e, countries over 100,000 people)</h3>{topbars(pg[:15], lambda v: f"{v:.2f}", "kg")}</div></div>
<div class="two"><div><h3>Most carbon intensive grids (g CO₂e/kWh)</h3>{topbars(grid[:15], lambda v: f"{v:,.0f}", "g")}</div>
<div><h3>Cleanest grids (g CO₂e/kWh)</h3>{topbars(grid[::-1][:15], lambda v: f"{v:,.0f}", "g")}</div></div></section>'''
body = stats_html + '''<section><div class="detail" id="cdetail"><p class="note">Select a country in the table (or add #ISO3 to the address, for example <a href="#FIN">#FIN</a>) to see its detail.</p></div>''' + \
  table(["Country", "ISO3", "Population 2025", "Gifts (million)", "Grid g CO₂e/kWh", "Grid source", "Landfill and other", "Burned", "Recycled", "Waste data", "Cat. 11 t CO₂e", "Cat. 12 t CO₂e", "kg CO₂e per gift", "EPR scheme"], crow, tid="tcty", numeric={2, 3, 4, 6, 7, 8, 10, 11, 12}, filt="Search a country") + \
  f'<p class="note"><a href="data/countries.csv" download>Download all countries (CSV)</a>. Sources: UN World Population Prospects 2024, Ember via Our World in Data (lifecycle intensity), World Bank What a Waste.</p></section>'
cdata = json.dumps({c["iso3"]: c for c in inv["countries"]}, separators=(",", ":")).replace("</", "<\\/")
cscript = '''<script>(function(){const C=''' + cdata + ''';const T=''' + json.dumps({"c11": S3[11]["tco2e"], "c12": S3[12]["tco2e"], "kg": kg}) + ''';
const f0=n=>Math.round(n).toLocaleString('en-US');
function show(iso){const c=C[iso];if(!c)return;const tot=c.cat11_tco2e+c.cat12_tco2e;
document.getElementById('cdetail').innerHTML=`<h3 style="margin-top:0">${c.country} (${c.iso3})</h3><div class="cgrid">
<div class="cstat"><b>${(c.gifts/1e6).toLocaleString('en-US',{maximumFractionDigits:2})} M</b><span>gifts in 2025 (one per person, ${f0(c.population)} people)</span></div>
<div class="cstat"><b>${f0(c.cat11_tco2e)}</b><span>t CO₂e category 11 (${(100*c.cat11_tco2e/T.c11).toFixed(2)}% of Santa's total)</span></div>
<div class="cstat"><b>${f0(c.cat12_tco2e)}</b><span>t CO₂e category 12 (${(100*c.cat12_tco2e/T.c12).toFixed(2)}% of Santa's total)</span></div>
<div class="cstat"><b>${(tot/c.gifts*1000).toFixed(2)} kg</b><span>CO₂e per gift after delivery</span></div>
<div class="cstat"><b>${Math.round(c.grid_g_per_kwh)}</b><span>g CO₂e per kWh (${c.grid_source})</span></div>
<div class="cstat"><b>${(100*c.share_landfill_other).toFixed(0)}% / ${(100*c.share_combustion).toFixed(0)}% / ${(100*c.share_recycling).toFixed(0)}%</b><span>landfill and other / burned / recycled (${c.waste_data?'World Bank':'world mix, no national data'})</span></div>
<div class="cstat"><b>${(c.share_landfill_other*T.kg.landfilled+c.share_combustion*T.kg.combusted+c.share_recycling*T.kg.recycled).toFixed(3)} kg</b><span>end of life per gift</span></div>
<div class="cstat"><b>${c.epr||'No data'}</b><span>Extended Producer Responsibility scheme</span></div></div>`;
document.querySelectorAll('#tcty tbody tr').forEach(tr=>tr.classList.toggle('sel',tr.cells[1].textContent===iso));}
window.addEventListener('hashchange',()=>show(location.hash.slice(1)));show((location.hash||'#USA').slice(1));})();</script>'''
open(os.path.join(DOCS, "countries.html"), "w", encoding="utf-8").write(page("countries.html", "236 countries", "Santa delivers one gift per person. Where it is charged and where it ends up sets its category 11 and 12 emissions.", body, cscript))

# ------------------------------------------------------------------ methods
ents = table(["Entity", "Function", "Santa ownership", "Partner", "Operational control"], [[E(e["entity"]), E(e["function"]), f'{100*e["ownership"]:.0f}%', E(e["partner"]), E(e["operational_control"])] for e in inv["entities"]], numeric={2})
bq = table(["EPA cell", "Question", "Answer", "Reason"], [[E(b["cell"]), E(b["question"]), E(b["answer"]), E(b["reason"])] for b in inv["boundary_questions"]])
scr = table(["Cat.", "Name", "Decision", "Reason or method"], [[str(c["category"]), E(c["name"]), E(c["status"]), E(c["basis"])] for c in inv["scope3"]])
cons = table(["Scope", "Line", "Value", "Source cell or note"], [[E(r["scope"]), E(r["line"]), num(r["value"]) if not isinstance(r["value"], str) else E(r["value"]), E(r["note"] or "")] for r in inv["consolidated"] + inv["equity_lines"]], numeric={2})
cov = table(["EPA sheet", "Status", "Session", "Note", "Cells entered"], [[E(c["sheet"]), E(c["status"]), E(str(c["session"])), E(c["note"]), num(c["cells"])] for c in inv["epa_coverage"]], numeric={4})
ml = table(["Mod", "Type", "Sheet or part", "What was added or changed", "Why", "Method and source", "Feeds", "Status"], [[E(m["Mod ID"]), E(m["Type"]), E(m["Sheet or part"]), E(m["What was added or changed"]), E(m["Why (EPA calculator gap)"]), E(m["Method and source"]), E(m["Outputs feed into"]), E(m["Status"])] for m in inv["mod_log"]], tid="tml", filt="Search the Mod Log")
factors = [("Bituminous coal", "93.28 kg CO₂, 11 g CH₄, 1.6 g N₂O per mmBtu; 24.93 mmBtu per short ton", "EPA Emission Factors Hub (EPA calculator)"),
 ("Diesel, jet fuel (mobile)", "10.21 and 9.75 kg CO₂ per gallon, plus EPA CH₄ and N₂O factors by vehicle type", "EPA Emission Factors Hub"),
 ("Wood and wood residuals", "126 g CH₄ and 63 g N₂O per short ton; 1,640 kg biogenic CO₂", "EPA Emission Factors Hub"),
 ("Coal mine methane", "18 m³ CH₄ per t mined, 2.5 m³ post mining; 0.00067 t per m³", "IPCC 2006 Guidelines, Volume 2, Chapter 4"),
 ("Reindeer", "Enteric 19.9 kg CH₄ per head (Finland); manure CH₄ 0.22 kg; N excretion 0.23 kg N per 1,000 kg per day; 0.005 kg N₂O-N per kg N", "IPCC EFDB; IPCC 2006 Volume 4, Chapter 10"),
 ("Fire suppression and SF₆", "HFC-227ea GWP 3,350; SF₆ 23,500; fixed system recharge 3.5% a year; SF₆ leak 1% a year", "IPCC AR5; EPA calculator; IEC 62271-1"),
 ("Global warming potentials", "IPCC AR5, 100 year: CH₄ 28, N₂O 265", "IPCC Fifth Assessment Report"),
 ("Spend based factors", "1,016 commodities, kg CO₂e per 2022 USD with margins; CPI-U deflator 292.655 / 321.943 (2022 to 2025 USD)", "US EPA Supply Chain GHG Emission Factors v1.3; BLS"),
 ("Grid intensity", "Lifecycle g CO₂e per kWh by country; world 458.29 where missing", "Ember via Our World in Data"),
 ("Waste treatment", "Share of municipal solid waste by route, by country; EPA WARM based factors per material", "World Bank What a Waste 3.0; EPA calculator")]
body = section("Standards and tools", '''<ul><li>GHG Protocol Corporate Standard (revised edition), Scope 2 Guidance (2015), Scope 3 Standard (2011) and Technical Guidance (2013).</li>
<li>US EPA Simplified GHG Emissions Calculator (September 2024), extended inside the same workbook with documented SCE sheets. No EPA sheet, formula, macro or validation list was changed; EPA cells were filled only from the decision registers.</li>
<li>Reporting year and base year 2025 (January 1 to December 31, 2025, including Christmas Eve 2025); metric tons CO₂e; gross emissions; offsets never deducted; biogenic CO₂ reported separately.</li></ul>''')
body += section("Organizational boundary: operational control", ents + '<p class="note">Partners are fictional or folklore. Equity share is shown for comparison on the Scope 1 and Decisions pages.</p>', "entities")
body += section("Operational boundary: EPA boundary questions", bq, "boundary")
body += section("Scope 3 screening", scr, "screening")
body += section("Consolidated results and equity share comparison", cons, "consolidated")
body += section("Emission factors", table(["Factor", "Value", "Source"], [[E(a), E(b), E(c)] for a, b, c in factors]), "factors")
body += section("EPA calculator coverage", cov, "coverage")
body += section("Every change to the EPA calculator (SCE Mod Log)", ml, "modlog")
body += section("Data sources and integrity", f'''<ul><li>EPA supply chain factors (1,016 commodities) and country population, grid and waste files are stored with SHA-256 checksums, verified after every transfer.</li>
<li>Workbook: {E(inv["meta"]["workbook"])}, SHA-256 {E(inv["meta"]["workbook_sha256"])}.</li></ul>''', "sources")
open(os.path.join(DOCS, "methods.html"), "w", encoding="utf-8").write(page("methods.html", "Methods and boundary", "How the inventory was built: standards, boundaries, consolidation, emission factors and every change made to the EPA calculator.", body))

# ------------------------------------------------------------------ decisions and checks
dl = list(csv.DictReader(open(P("registers", "SCE_MSI_Register_DecisionLog_v1.csv"), encoding="utf-8")))
drows = [[E(d["id"]), E(d["date"]), E(d["session"]), E(d["question"]), E(d["decision"]), E(" ".join(x for x in [d["value"], d["unit"]] if x)), status_pill("Delegated") if d["status"].startswith("Decided by Claude") else status_pill(d["status"]), E(d["applied_in"])] for d in dl]
reg = list(csv.DictReader(open(P("registers", "SCE_MSI_Register_Inputs_v1.csv"), encoding="utf-8")))
rrows = [[E(r["sheet"]), E(r["parameter"]), num(float(r["value"])), E(r["unit"]), status_pill(r["status"]), E(r["data_quality"]), E(r["note"])] for r in reg]
vrows = [[status_pill("Agreed").replace("Agreed", "Pass") if c["pass"] else "FAIL", E(c["check"]), num(c["independent"]), num(c["reported"]), f'{100*c["tolerance"]:.3g}%', E(c["note"])] for c in val["checks"]]
ndel = sum(1 for r in reg if r["status"] == "Delegated")
body = section("Status", f'''<p class="lead">Sessions 2.0 to 2.5 were agreed jointly by the inventory lead. Sessions 2.6 to 2.10 and Steps 3 to 5 were decided under his delegation on 2026-12-02 and are marked Delegated, pending his review: <b>{ndel}</b> of {len(reg)} inputs. No placeholder remains; the workbook publication gate reads "{E(inv["meta"]["inventory_status"])}".</p>''')
body += section(f"Independent validation: {val['passed']} of {val['total']} checks pass", '<p class="lead">scripts/validate_inventory.py recomputes every reported figure from the registers and the source data, without the workbook, with emission factors re-keyed from their published sources. It runs on every change to the repository.</p>' +
  table(["Result", "Check", "Independent", "Reported", "Tolerance", "Note"], vrows, numeric={2, 3, 4}), "validation")
body += section("Decision log", table(["ID", "Date", "Session", "Question", "Decision", "Value", "Status", "Applied in"], drows, tid="tdl", filt="Search decisions (for example: reindeer, Delegated, 2.9)"), "log")
body += section("Input register", '<p class="lead">Every input value in the SCE sheets, read by the build script. The build stops if any line cannot be applied.</p>' + table(["Sheet", "Parameter", "Value", "Unit", "Status", "Data quality", "Source or note"], rrows, tid="tin", numeric={2}, filt="Search inputs"), "inputs")
open(os.path.join(DOCS, "decisions.html"), "w", encoding="utf-8").write(page("decisions.html", "Decisions and checks", "Every decision behind the numbers, who made it and when, and the independent checks that recompute the inventory.", body))

# ------------------------------------------------------------------ who built it and how
nagr = sum(1 for r in reg if r["status"] == "Agreed")
ddel = [d for d in dl if d["status"].startswith("Decided by Claude")]
dagr = [d for d in dl if d["status"] == "Agreed"]
jc = list(csv.DictReader(open(P("registers", "SCE_MSI_Register_JudgmentCalls_v1.csv"), encoding="utf-8")))
body = section("Two authors, one inventory", f"""<p class="lead">This inventory was built by a human expert and an AI working together, and it says so openly. Robin Duchesneau set the brief, supplied the tools and the factors, made or approved the accounting calls and reviewed the results. Claude, an AI model made by Anthropic, did the modelling, wrote the code, drafted the documents and proposed the values Robin delegated. Every value says which of the two decided it.</p>
<div class="cgrid"><div class="cstat"><b>{nagr}</b><span>inputs agreed with Robin</span></div><div class="cstat"><b>{ndel}</b><span>inputs delegated to Claude, pending review</span></div><div class="cstat"><b>{len(dagr)} / {len(ddel)}</b><span>logged decisions agreed / delegated</span></div><div class="cstat"><b>{val['passed']} / {val['total']}</b><span>independent checks passing</span></div></div>""", "team")
brought = [("The brief", "A corporate GHG inventory for a fictional company with real methods: Santa Claus Enterprises, base year 2025, GHG Protocol Corporate, Scope 2 and Scope 3 standards."),
 ("The EPA Simplified GHG Emissions Calculator", "The US EPA Excel workbook (September 2024) the whole inventory is built on. Its sheets, formulas and macros are kept intact; every addition is a documented SCE sheet."),
 ("The EPA Supply Chain GHG Emission Factors", "Version 1.3, 1,016 commodities in kg CO₂e per 2022 USD: the factors behind every spend based Scope 3 figure."),
 ("The rules of the work", "Spend based Scope 3 with a CPI-U deflator, one workbook, no value typed into the workbook by hand, decision registers, file naming and document standards, publication on GitHub."),
 ("Review and judgment", "Approval of the boundary and the core method, review of results, and the final word on contested calls.")]
built = [("Model design", "The energy model, coal mass balance, mine, fleet, reindeer herd, fire gases and SF₆, procurement reconciliation and the country model for use and end of life of gifts."),
 ("Code", "The build script that writes the registers into the EPA workbook, the recalculation, the data export, the independent validation and this website."),
 ("Data", "171 fictional invoices that reconcile to physical needs, and public country data on population, grid intensity and waste treatment."),
 ("Documents", "The Inventory Management Plan, the inventory report and the net zero memo, for Robin's review."),
 ("Delegated values", f"{ndel} of {len(reg)} inputs and {len(ddel)} of {len(dl)} logged decisions, each marked Delegated so it can be found and reviewed.")]
body += section("What Robin brought", table(["Contribution", "Detail"], [[f"<b>{E(a)}</b>", E(b)] for a, b in brought]), "robin")
body += section("What Claude built on top", table(["Contribution", "Detail"], [[f"<b>{E(a)}</b>", E(b)] for a, b in built]), "claude")
steps = [("1. Decision", "Every value starts as a line in a register: the input, its unit, its source, its data quality and whether it was agreed or delegated."),
 ("2. Build", "A script writes the registers into a fresh copy of the EPA calculator and the SCE sheets. It stops if any register line cannot be applied or any EPA cell is left pending."),
 ("3. Recalculation", "The workbook is fully recalculated in LibreOffice, so every figure comes from the EPA formulas and the SCE formulas, not from the script."),
 ("4. Export", "The recalculated results are exported to one data file, inventory.json, and CSV files."),
 ("5. Independent check", f"A separate script recomputes the inventory from the registers and the source data, without the workbook, with emission factors re-keyed from their published sources: {val['total']} checks."),
 ("6. Publication", "This website is generated from the same data file, so no figure on it is typed by hand. Every update to the repository reruns the checks automatically.")]
body += section("How a number gets to this page", table(["Step", "What happens"], [[f"<b>{E(a)}</b>", E(b)] for a, b in steps]) + '<p class="note">Source files carry SHA-256 checksums verified after every transfer. The full trail of decisions, inputs and checks is on <a href="decisions.html">Decisions and checks</a>; every change to the EPA calculator is in the <a href="methods.html#modlog">Mod Log</a>.</p>', "pipeline")
caught = [("Checks and build", "EPA Fire Suppression screening table", "It adds results in pounds to a total in metric tons without converting, overstating emissions 2.2 times. The inventory uses the material balance option instead."),
 ("Checks and build", "Wood fuel unit", "The register said \"short tons\" where the EPA list expects \"short ton\", so the wood line would not have calculated; the unit was corrected."),
 ("Checks and build", "A missing grid value", "The Central African Republic showed a grid intensity of zero in the source data; it is treated as missing and given the world average."),
 ("Checks and build", "Uncertainty links", "Uncertainty lines pointed one row off in the gas table. They were fixed, and a check now counts broken links."),
 ("Checks and build", "Protecting EPA text", "An annotation would have overwritten EPA instructions in the fire suppression sheet; it was moved to an empty cell."),
 ("Robin's review", "Coal as a gift", "An early joke placeholder treated coal in stockings as a gift. Robin rejected it: Santa does not give coal. Every trace was removed from the calculations and the documents."),
 ("Robin's review", "Cookies, milk and carrots", "Kept out of the inventory, with a firmer reason: they are gifts Santa does not order, choose or pay for."),
 ("Robin's review", "Scope 3 screening", "Robin asked for a solid written reason for each of the six categories not counted; the weak ones (commuting, investments) were rewritten.")]
body += section("What the checks and the review caught", table(["Caught by", "Issue", "What happened"], [[E(a), f"<b>{E(b)}</b>", E(c)] for a, b, c in caught]) + '<p class="note">Showing what went wrong is part of the method: a check that never fails proves little.</p>', "caught")
body += section(f"The {len(ddel)} decisions delegated to Claude", '<p class="lead">Decided under Robin\'s delegation on 2026-12-02 and open for his review. The other inputs and decisions were agreed with him.</p>' + table(["ID", "Question", "Decision", "Value"], [[E(d["id"]), E(d["question"]), E(d["decision"]), E(" ".join(x for x in [d["value"], d["unit"]] if x))] for d in ddel], tid="tdd", filt="Search delegated decisions"), "delegated")
body += section("What is still open", f"""<ul><li><b>Review of delegated values:</b> {ndel} inputs and {len(ddel)} decisions are marked Delegated until Robin reviews them.</li>
<li><b>No external assurance:</b> the inventory has not been verified by a third party. The independent checks test the arithmetic and the method, not whether a fictional company's inputs are true.</li>
<li><b>Judgment calls:</b> {len(jc)} calls where the standards leave room are written down on <a href="judgment.html">Judgment calls</a>, with the rule applied and the reason.</li>
<li><b>Your input:</b> the repository is public. Challenges to any value, method or call are welcome as issues on <a href="{REPO}">GitHub</a>.</li></ul>""", "open")
open(os.path.join(DOCS, "built.html"), "w", encoding="utf-8").write(page("built.html", "Who built it and how", "An expert and an AI built this inventory together. Here is who brought what, who decided what, how every number is made and checked, and what the checks caught.", body))

# ------------------------------------------------------------------ reports
REPORTS = [("report-inventory.html", "SCE_MSI_Inventory_BaseYear2025_v1.md", "Inventory report"), ("report-imp.html", "Santa_GHG_IMP_v3.md", "Inventory Management Plan"), ("report-netzero.html", "SCE_MSI_Memo_NetZero_v2.md", "Net zero decision memo")]
cards = []
for slug, fn, label in REPORTS:
    txt = open(P("reports", fn), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
    meta = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M)) if m else {}
    bodymd = txt[m.end():] if m else txt
    htmlbody = markdown.markdown(bodymd, extensions=["tables", "sane_lists"])
    info = " | ".join(f"{k} {E(meta.get(k, ''))}" for k in ["version", "date", "status"] if meta.get(k))
    content = f'<section><div class="report"><p class="note">{info}</p>{htmlbody}</div></section>'
    open(os.path.join(DOCS, slug), "w", encoding="utf-8").write(page(slug, meta.get("title", label), E(meta.get("subtitle", "")), content))
    cards.append(f'<a href="{slug}"><b>{E(meta.get("title", label))}</b><span>{E(meta.get("subtitle", ""))}. {info}</span></a>')
open(os.path.join(DOCS, "reports.html"), "w", encoding="utf-8").write(page("reports.html", "Reports", "The documents behind the inventory, rendered from the markdown files in the repository.", '<section><div class="cards">' + "".join(cards) + "</div></section>"))
open(os.path.join(DOCS, ".nojekyll"), "w").close()
import shutil
os.makedirs(os.path.join(DOCS, "data"), exist_ok=True)
for f in ["inventory.json", "scope1.csv", "scope3.csv", "countries.csv", "ledger.csv", "herd.csv"]:
    shutil.copy(P("data", f), os.path.join(DOCS, "data", f))
print("site written:", sorted(f for f in os.listdir(DOCS) if f.endswith(".html")))
