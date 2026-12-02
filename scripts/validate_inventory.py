"""Independent validation of the published Santa Claus Enterprises inventory.

Recomputes every reported line from the decision registers and the source data,
without the workbook, and compares with data/inventory.json. Standard library only.

Usage (from the repository root):
    python3 scripts/validate_inventory.py [--write]
--write saves the results to data/validation.json for the web page.
Exit code 0 when every check passes, 1 otherwise.

Emission factors below are re-keyed from their published sources (EPA GHG Emission
Factors Hub as used in the EPA Simplified GHG Emissions Calculator, IPCC AR5), so a
transcription error in the workbook would show up here.
"""
import csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
inv = json.load(open(P("data", "inventory.json"), encoding="utf-8"))
REG = {}
for r in csv.DictReader(open(P("registers", "SCE_MSI_Register_Inputs_v1.csv"), encoding="utf-8")):
    REG[(r["sheet"], r["parameter"])] = r
def R(sheet, param):
    return float(REG[(sheet, param)]["value"])

# ---- published constants (independent re-key) ----
GWP = {"CH4": 28, "N2O": 265, "HFC-227ea": 3350, "SF6": 23500}
COAL = {"co2_kg_mmbtu": 93.28, "ch4_g_mmbtu": 11, "n2o_g_mmbtu": 1.6, "mmbtu_per_short_ton": 24.93}
MOBILE_CO2 = {"diesel": 10.21, "jet": 9.75}           # kg CO2 per gallon
WOOD = {"ch4_g_st": 126, "n2o_g_st": 63, "co2_bio_kg_st": 1640}
FIXED_LEAK = 0.035
WARM = {  # t CO2e per short ton: recycled, landfilled, combusted (NA -> landfilled)
 "plastics": (0.22, 0.02, 2.34), "wood": (0.17, 0.17, 0.05), "textiles": (0.02, 0.02, 1.68), "paper": (0.07, 0.89, 0.05),
 "electronics": (0.02, 0.02, 0.96), "metal": (0.23, 0.02, 0.01), "paint": (0.22, 0.02, 2.34), "box": (0.11, 1.00, 0.05), "wrap": (0.07, 0.86, 0.05)}
WORLD_GRID = 458.29

results = []
def check(name, independent, reported, tol, note=""):
    ok = abs(independent - reported) <= tol * max(abs(reported), 1e-9) if reported else abs(independent) < 1e-6
    results.append((ok, name, independent, reported, tol, note))

AD, FL, FS, PR, CN, FR, RD, CM = ("SCE Activity Data", "SCE Fleet", "SCE Fire and SF6", "SCE Procurement", "SCE Countries", "SCE Franchises", "SCE Reindeer", "SCE Coal Mine Methane")
g = R(AD, "Gifts per year")
elves = g / (R(AD, "Gifts per elf hour") * R(AD, "Working hours per elf per year"))
prod, pack, wrap = R(AD, "Product mass per gift"), R(AD, "Packaging mass per gift"), R(AD, "Wrapping mass per gift")
# ---- energy and coal ----
e_work = g * prod * R(AD, "Workshop electricity per kg of product") / 1000                      # MWh
e_dc = g * R(AD, "Data center IT energy per person per check") * R(AD, "Checks per year") * R(AD, "Data center PUE") / 1000
wh_area = g * R(AD, "Packaged gift volume") / (R(AD, "Warehouse rack height") * R(AD, "Usable share of warehouse floor"))
heat = elves * R(AD, "Heat demand per elf") + wh_area * R(AD, "Warehouse heat intensity") / 1000
geo = R(AD, "Geothermal share of energy demand")
mmbtu_ps = (e_work + e_dc) / R(AD, "Power station efficiency") * (1 - geo) * 3.412142
mmbtu_bl = heat / R(AD, "Boiler efficiency (heat)") * (1 - geo) * 3.412142
ef_coal = COAL["co2_kg_mmbtu"] + COAL["ch4_g_mmbtu"] / 1000 * GWP["CH4"] + COAL["n2o_g_mmbtu"] / 1000 * GWP["N2O"]
coal_t = (mmbtu_ps + mmbtu_bl) * ef_coal / 1000
S1 = {s["id"]: s["tco2e"] for s in inv["scope1"]}
check("Scope 1 coal combustion", coal_t, S1["coal"], 0.001, "EPA uses a per short ton coal factor; difference about 0.02%")
short_tons = (mmbtu_ps + mmbtu_bl) / COAL["mmbtu_per_short_ton"]
mine = short_tons * 0.90718474 * (R(CM, "Mining emission factor (underground)") + R(CM, "Post mining emission factor (underground)")) * R(CM, "CH4 density") * GWP["CH4"]
check("Scope 1 coal mine methane", mine, S1["mine"], 0.001)
# ---- fleet ----
b5 = g * (prod + pack + wrap) / 1000
b7 = b5 * R(FL, "Production scrap share"); b9 = elves * R(FL, "Elf food per elf")
b10, b11 = R(FL, "Ground diesel freight"), R(FL, "Other supplies freight")
b12 = b5 + b7 + b9 + b10 + b11
air = g * prod * R(FL, "Electronics and batteries share of product mass") / 1000
sea = b12 - air
gal_ice = sea * R(FL, "Icebreaker route distance") * R(FL, "Icebreaker fuel intensity") / 1e6 * 1000 / R(FL, "Marine gas oil density")
gal_air = air * R(FL, "Air route distance") * R(FL, "Aircraft fuel intensity") / 1000 * 1000 / R(FL, "Jet fuel density")
gal_dsl = b10 * 1000 / R(FL, "Diesel density")
mob_co2 = ((gal_ice + gal_dsl) * MOBILE_CO2["diesel"] + gal_air * MOBILE_CO2["jet"]) / 1000
check("Scope 1 mobile combustion (CO2 only vs CO2e)", mob_co2, S1["mobile"], 0.025, "CH4 and N2O add about 1.5% in the EPA calculator")
# ---- fire suppression and SF6 ----
it_mw = g * R(AD, "Data center IT energy per person per check") * R(AD, "Checks per year") / 1000 / 8760
hfc = it_mw * 1000 / R(FS, "IT power density of data halls") * R(FS, "Data hall ceiling height") * R(FS, "HFC-227ea design quantity")
fire = (hfc * GWP["HFC-227ea"] + R(FS, "Mine CO2 system capacity") + R(FS, "Power station CO2 system capacity")) * FIXED_LEAK / 1000
check("Scope 1 fire suppression", fire, S1["fire"], 0.001)
sf6 = (R(FS, "SF6 nameplate, power station switchgear") + R(FS, "SF6 nameplate, data center substation")) * R(FS, "SF6 annual leak rate") * GWP["SF6"] / 1000
check("Scope 1 SF6", sf6, S1["sf6"], 0.0001)
wood_st = elves / R(AD, "Elves per dwelling") * R(AD, "Firewood per dwelling")
check("Scope 1 wood CH4 and N2O", wood_st * (WOOD["ch4_g_st"] * GWP["CH4"] + WOOD["n2o_g_st"] * GWP["N2O"]) / 1e6, S1["wood"], 0.01)
check("Memo biogenic CO2", wood_st * WOOD["co2_bio_kg_st"] / 1000, inv["totals"]["biogenic_co2_memo"], 0.001)
head = R(RD, "Reindeer herd")
n_kg = R(RD, "Average live weight") / 1000 * R(RD, "Nitrogen excretion rate") * 365
per_rd = (R(RD, "Enteric fermentation emission factor") + R(RD, "Manure management CH4 emission factor")) / 1000 * GWP["CH4"] + n_kg * R(RD, "Direct N2O emission factor, solid storage") * 44 / 28 / 1000 * GWP["N2O"]
check("Scope 1 reindeer", per_rd * head, S1["reindeer"], 0.0001)
check("Herd list = herd size", len(inv["herd"]), head, 0)
# ---- Scope 3, categories 1 to 6 from the ledger ----
EF = {r["2017 NAICS Code"]: float(r["Supply Chain Emission Factors with Margins"]) for r in csv.DictReader(open(P("emission_factor_V1", "SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv"), encoding="utf-8-sig"))}
defl = 292.655 / R("SCE EEIO Factors", "CPI-U reporting year average")   # CPI-U 2022 / CPI-U 2025 (D-BY-03)
led = list(csv.DictReader(open(P("data", "ledger.csv"), encoding="utf-8")))
cat = {}
qty = {}
for l in led:
    c = int(l["category"]); cat[c] = cat.get(c, 0) + float(l["amount_usd"]) * defl * EF[l["naics"]] / 1000
    if l["quantity"]:
        qty[l["key"]] = qty.get(l["key"], 0) + float(l["quantity"])
check("Reporting year is 2025 (D-BY-01)", inv["meta"]["reporting_year"], 2025, 0)
check("Every ledger invoice dated in 2025", sum(1 for l in led if not str(l["date"]).startswith("2025-")), 0, 0)
S3 = {s["category"]: s["tco2e"] for s in inv["scope3"]}
for c in range(1, 7):
    check("Scope 3 category %d (ledger x EPA factor x CPI deflator)" % c, cat.get(c, 0), S3[c], 0.0001)
pt = g * prod * (1 + R(FL, "Production scrap share")) / 1000
el = R(FL, "Electronics and batteries share of product mass")
need = {"L01": pt * R(PR, "Plastics share of product mass"), "L02": pt * R(PR, "Wood share of product mass"), "L03": pt * R(PR, "Textiles share of product mass"),
        "L04": pt * R(PR, "Paper share of product mass"), "L05": pt * el * R(PR, "Batteries share of electronics mass"),
        "L06": pt * el * R(PR, "Printed circuit assemblies share of electronics mass"), "L07": pt * el * R(PR, "Semiconductors share of electronics mass"),
        "L08": pt * R(PR, "Metal share of product mass"), "L09": pt * R(PR, "Paint share of product mass"),
        "L10": g * pack * (1 + R(FL, "Production scrap share")) / 1000, "L11": g * wrap * (1 + R(FL, "Production scrap share")) / 1000,
        "L32": gal_ice, "L33": gal_air, "L34": gal_dsl * R(FL, "Mining equipment share of ground diesel"), "L35": gal_dsl * (1 - R(FL, "Mining equipment share of ground diesel")),
        "L36": b12 - b10}
for k, q in need.items():
    check("Ledger quantity %s = physical requirement" % k, q, qty.get(k, 0), 0.001)
check("Material shares sum to 1", sum(R(PR, p) for p in ["Plastics share of product mass", "Wood share of product mass", "Textiles share of product mass", "Paper share of product mass", "Metal share of product mass", "Paint share of product mass"]) + el, 1.0, 1e-9)
# ---- categories 11 and 12 by country ----
pg = list(csv.DictReader(open(P("country_data_V2", "SCE_MSI_Data_CountryPopGrid_v2.csv"), encoding="utf-8")))
wr = {r["iso3"]: r for r in list(csv.DictReader(open(P("country_data_V2", "SCE_MSI_Data_CountryWaste_v1.csv"), encoding="utf-8")))[1:]}
f = lambda x: float(x) if x not in (None, "") else 0.0
pop = sum(float(r["population_2025"]) for r in pg)
LAND = ["open_dump", "controlled_landfill", "sanitary_landfill", "unspecified_landfill", "anaerobic_digestion", "composting", "mbt", "other", "uncollected", "unaccounted"]
mix = {}
for r in pg:
    w = wr.get(r["iso3"], {})
    la, co, re_ = sum(f(w.get(c)) for c in LAND), f(w.get("incineration")) + f(w.get("rdf")), f(w.get("recycling"))
    t = la + co + re_
    mix[r["iso3"]] = (la / t, co / t, re_ / t) if t > 0 else None
wpop = sum(float(r["population_2025"]) for r in pg if mix[r["iso3"]])
world = [sum(float(r["population_2025"]) * mix[r["iso3"]][i] for r in pg if mix[r["iso3"]]) / wpop for i in range(3)]
mass = {"plastics": prod * R(PR, "Plastics share of product mass"), "wood": prod * R(PR, "Wood share of product mass"), "textiles": prod * R(PR, "Textiles share of product mass"),
        "paper": prod * R(PR, "Paper share of product mass"), "electronics": prod * el, "metal": prod * R(PR, "Metal share of product mass"),
        "paint": prod * R(PR, "Paint share of product mass"), "box": pack, "wrap": wrap}
kg = [sum(mass[m] * WARM[m][i] for m in mass) / 0.90718474 for i in range(3)]   # recycled, landfilled, combusted kg CO2e per gift
c11 = c12 = 0.0
inv_c = {c["iso3"]: c for c in inv["countries"]}
worst = 0.0
for r in pg:
    gifts = float(r["population_2025"]) * g / pop
    grid = float(r["grid_gco2e_per_kwh"]) if r["grid_gco2e_per_kwh"] and float(r["grid_gco2e_per_kwh"]) > 0 else WORLD_GRID   # D-2.9-07
    a = gifts * R(CN, "Share of gifts that use electricity") * R(CN, "Electricity use per powered gift") * R(CN, "Powered gift lifetime") * grid / 1e6
    m = mix[r["iso3"]] or world
    b = gifts * (m[0] * kg[1] + m[1] * kg[2] + m[2] * kg[0]) / 1000
    c11 += a; c12 += b
    worst = max(worst, abs(a - inv_c[r["iso3"]]["cat11_tco2e"]) / max(a, 1e-9), abs(b - inv_c[r["iso3"]]["cat12_tco2e"]) / max(b, 1e-9))
check("Scope 3 category 11 (236 countries)", c11, S3[11], 0.0001)
check("Scope 3 category 12 (236 countries)", c12, S3[12], 0.0001)
check("Largest country level difference, categories 11 and 12", worst, 0.0, 0.0, "must be below 0.01%") if worst > 1e-4 else results.append((True, "Largest country level difference, categories 11 and 12", worst, 0.0, 1e-4, "below 0.01%"))
usa = next(r for r in pg if r["iso3"] == "USA")
grotto = R(FR, "Grotto lighting and display load") * R(FR, "Opening hours per day") * R(FR, "Season length") + R(FR, "Grotto floor area") * R(FR, "Mall energy intensity") * R(FR, "Season length") / 365
check("Scope 3 category 14", R(FR, "Licensed mall Santas") * grotto * float(usa["grid_gco2e_per_kwh"]) / 1e6, S3[14], 0.0001)
# ---- by gas (v14) ----
G = inv["gases"]["totals_t"]
coal_co2 = (mmbtu_ps + mmbtu_bl) * COAL["co2_kg_mmbtu"] / 1000
check("Scope 1 CO2 (coal, fleet, fire systems)", coal_co2 + mob_co2 + (R(FS, "Mine CO2 system capacity") + R(FS, "Power station CO2 system capacity")) * FIXED_LEAK / 1000, G["co2"], 0.001, "coal CO2 by mmBtu factor")
ch4_t = (mmbtu_ps + mmbtu_bl) * COAL["ch4_g_mmbtu"] / 1e6 + mine / GWP["CH4"] + head * (R(RD, "Enteric fermentation emission factor") + R(RD, "Manure management CH4 emission factor")) / 1000 + wood_st * WOOD["ch4_g_st"] / 1e6
NONROAD = {"ships_diesel": (6.40811439749081, 0.172329769653637), "aircraft_jet": (0.0, 0.300225268100768), "mining_diesel": (1.01163957370746, 0.941431149033759), "industrial_diesel": (0.421250548042225, 0.603154193787731)}  # g per gallon, EPA
msh = R(FL, "Mining equipment share of ground diesel")
gal = {"ships_diesel": gal_ice, "aircraft_jet": gal_air, "mining_diesel": gal_dsl * msh, "industrial_diesel": gal_dsl * (1 - msh)}
ch4_t += sum(gal[k] * NONROAD[k][0] for k in gal) / 1e6
check("Scope 1 CH4 (t of gas)", ch4_t, G["ch4"], 0.002)
n2o_t = (mmbtu_ps + mmbtu_bl) * COAL["n2o_g_mmbtu"] / 1e6 + head * n_kg * R(RD, "Direct N2O emission factor, solid storage") * 44 / 28 / 1000 + wood_st * WOOD["n2o_g_st"] / 1e6 + sum(gal[k] * NONROAD[k][1] for k in gal) / 1e6
check("Scope 1 N2O (t of gas)", n2o_t, G["n2o"], 0.005, "EPA uses per short ton coal factors; about 0.2% apart")
check("Scope 1 HFC-227ea (t of gas)", hfc * FIXED_LEAK / 1000, G["hfc227ea"], 0.0001)
check("Scope 1 SF6 (t of gas)", sf6 / GWP["SF6"], G["sf6"], 0.0001)
check("Gas totals x GWP = Scope 1", G["co2"] + G["ch4"] * GWP["CH4"] + G["n2o"] * GWP["N2O"] + G["hfc227ea"] * GWP["HFC-227ea"] + G["sf6"] * GWP["SF6"], inv["totals"]["scope1"], 1e-6)
ev = {e["entity"]: e for e in inv["entity_view"]}
check("Entity view: Scope 1 sums to the total", sum(e["scope1"] for e in inv["entity_view"]), inv["totals"]["scope1"], 1e-6)
check("Entity view: totals sum to gross", sum(e["total"] for e in inv["entity_view"]), inv["totals"]["gross"], 1e-6)
ent_led = {}
for l in led:
    ent_led[l["entity"]] = ent_led.get(l["entity"], 0) + float(l["amount_usd"]) * defl * EF[l["naics"]] / 1000
worst_e = max(abs(ent_led.get(k, 0) - e["scope3_cat1_6"]) / max(e["scope3_cat1_6"], 1) for k, e in ev.items())
check("Entity view: ledger by receiving entity (largest relative difference)", worst_e, 0.0, 0.0, "must be below 0.01%") if worst_e > 1e-4 else results.append((True, "Entity view: ledger by receiving entity (largest relative difference)", worst_e, 0.0, 1e-4, "below 0.01%"))
FC = inv["financial_control"]
np3 = ev["North_Pole_3 LLC"]["scope1"]; np4 = ev["North_Pole_4 LLC"]["scope1"]
check("Financial control Scope 1", inv["totals"]["scope1"] - np3 - 0.5 * np4, FC["Scope 1, financial control"], 1e-6)
check("Financial control Scope 3 (mine moves to category 3)", inv["totals"]["scope3"] + np3, FC["Scope 3, financial control"], 1e-6)
U = inv["uncertainty"]
import math
check("Uncertainty lines cover the gross total", sum(u["tco2e"] for u in U["lines"]), inv["totals"]["gross"], 1e-6)
check("Combined uncertainty, gross, lower bound", math.sqrt(sum((u["tco2e"] * u["lower"]) ** 2 for u in U["lines"])) / inv["totals"]["gross"], U["combined"]["Gross total combined"]["lower"], 1e-6)
EP = inv["epr"]
check("EPR: product + packaging + wrapping = gift mass x gifts", sum(e["product_t"] + e["packaging_t"] + e["wrapping_t"] for e in EP), g * (prod + pack + wrap) / 1000, 1e-6)
check("EPR: batteries = gifts x product x electronics share x battery share", sum(e["batteries_t"] for e in EP), g * prod * el * R(PR, "Batteries share of electronics mass") / 1000, 1e-6)
# ---- totals, consolidation and integrity ----
T = inv["totals"]
check("Scope 1 total = sum of lines", sum(S1.values()), T["scope1"], 1e-9)
check("Scope 3 total = sum of categories", sum(S3.values()), T["scope3"], 1e-9)
check("Gross = Scope 1 + Scope 2 location + Scope 3", T["scope1"] + T["scope2_location"] + T["scope3"], T["gross"], 1e-9)
check("Scope 2 location based is zero (no purchased energy)", T["scope2_location"], 0, 0)
check("Offsets not deducted (gross independent of offsets)", T["offsets_memo"], 0, 0)
rate = (mmbtu_ps * ef_coal / 1000) / (e_work + e_dc)
eq1 = T["scope1"] - 0.4 * (mmbtu_ps * ef_coal / 1000 + R(FS, "Power station CO2 system capacity") * FIXED_LEAK / 1000 + R(FS, "SF6 nameplate, power station switchgear") * R(FS, "SF6 annual leak rate") * GWP["SF6"] / 1000) \
      - 0.51 * (mine + gal_dsl * R(FL, "Mining equipment share of ground diesel") * MOBILE_CO2["diesel"] / 1000 + R(FS, "Mine CO2 system capacity") * FIXED_LEAK / 1000) \
      - 0.5 * (hfc * FIXED_LEAK * GWP["HFC-227ea"] / 1000 + R(FS, "SF6 nameplate, data center substation") * R(FS, "SF6 annual leak rate") * GWP["SF6"] / 1000)
check("Equity share Scope 1", eq1, inv["equity_share"]["scope1"], 0.001)
check("Equity share Scope 2", rate * 0.4 * (e_work + e_dc * 0.5), inv["equity_share"]["scope2"], 0.001)
placeholders = [k for k, r in REG.items() if r["status"] == "Placeholder"]
check("No placeholder in the input register", len(placeholders), 0, 0)
check("Workbook publication gate", 0 if str(inv["meta"]["inventory_status"]).startswith("Complete") else 1, 0, 0)

fails = [r for r in results if not r[0]]
w = max(len(r[1]) for r in results)
for ok, name, a, b, tol, note in results:
    print("%s  %-*s  independent %16.2f  reported %16.2f  %s" % ("PASS" if ok else "FAIL", w, name, a, b, note))
print("\n%d checks, %d failed" % (len(results), len(fails)))
if "--write" in sys.argv:
    json.dump({"total": len(results), "passed": len(results) - len(fails), "failed": len(fails),
               "checks": [{"pass": ok, "check": name, "independent": a, "reported": b, "tolerance": tol, "note": note} for ok, name, a, b, tol, note in results]},
              open(P("data", "validation.json"), "w", encoding="utf-8"), indent=1)
sys.exit(1 if fails else 0)
