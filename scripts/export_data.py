"""Export the recalculated inventory workbook to the public data files.

Usage:
    python3 export_data.py <recalculated.xlsx> <built.xlsm> <registers folder> <output data folder>

Reads only cached values of a fully recalculated copy (scripts/recalc_libreoffice.py).
Writes data/inventory.json plus CSV tables. No value is typed by hand.
"""
import csv, hashlib, json, os, sys, datetime
import openpyxl

XL, XLSM, REG, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
wb = openpyxl.load_workbook(XL, data_only=True, read_only=True)
def v(sheet, cell):
    x = wb[sheet][cell].value
    return x
def rows(sheet, rng):
    return [[c.value for c in r] for r in wb[sheet][rng]]
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

CS = "SCE Consolidated Summary"
# coal line from the EPA Stationary Combustion calculation table (row 104 = bituminous coal)
sc = "Stationary Combustion"
coal = (v(sc, "C104") + v(sc, "D104") / 1000 * 28 + v(sc, "E104") / 1000 * 265) / 1000
stat = v("Summary", "G32")
scope1 = [
    {"id": "coal", "source": "Coal combustion, power station and heating boilers", "entities": ["North_Pole_2 LLC", "North_Pole_1 LLC"], "method": "EPA Stationary Combustion, bituminous coal", "tco2e": coal},
    {"id": "mine", "source": "Coal mine methane, mining and post mining", "entities": ["North_Pole_3 LLC"], "method": "IPCC 2006 Tier 1, underground", "tco2e": v(CS, "C6")},
    {"id": "mobile", "source": "Mobile combustion: icebreakers, leased cargo aircraft, mining equipment, snowplows", "entities": ["North_Pole_6 LLC", "North_Pole_3 LLC", "North_Pole_1 LLC"], "method": "EPA Mobile Sources; fuel from freight demand", "tco2e": v("Summary", "G33")},
    {"id": "fire", "source": "Fire suppression (HFC-227ea data halls, CO2 mine and power station)", "entities": ["North_Pole_4 LLC", "North_Pole_3 LLC", "North_Pole_2 LLC"], "method": "EPA Fire Suppression, Option 2", "tco2e": v("Summary", "G35")},
    {"id": "sf6", "source": "SF6 from gas insulated switchgear", "entities": ["North_Pole_2 LLC", "North_Pole_4 LLC"], "method": "Nameplate x leak rate x GWP", "tco2e": v(CS, "C8")},
    {"id": "wood", "source": "Wood fireplaces (CH4 and N2O)", "entities": ["North_Pole_1 LLC"], "method": "EPA Stationary Combustion, wood and wood residuals", "tco2e": stat - coal},
    {"id": "reindeer", "source": "Reindeer (enteric CH4, manure CH4 and N2O)", "entities": ["North_Pole_7 LLC"], "method": "IPCC 2006 Tier 1, reindeer specific enteric factor", "tco2e": v(CS, "C7")},
]
s3names = {1: "Purchased goods and services", 2: "Capital goods", 3: "Fuel and energy related activities", 4: "Upstream transportation and distribution", 5: "Waste generated in operations",
           6: "Business travel", 7: "Employee commuting", 8: "Upstream leased assets", 9: "Downstream transportation and distribution", 10: "Processing of sold products",
           11: "Use of sold products", 12: "End of life treatment of sold products", 13: "Downstream leased assets", 14: "Franchises", 15: "Investments"}
sup = {}
for r in rows("SCE Scope 3 Supplement", "A5:M14"):
    if not r[0]:
        continue
    c = int(str(r[0]).split()[-1])
    sup.setdefault(c, {"tco2e": 0.0, "method": r[11], "lines": []})
    sup[c]["tco2e"] += r[8] or 0
    sup[c]["lines"].append({"source": r[1], "activity": r[2], "unit": r[3], "tco2e": r[8], "data_quality": r[11]})
screen = {r[0]: (r[2], r[3]) for r in rows("SCE Boundary", "A22:D36") if isinstance(r[0], (int, float))}
scope3 = []
for c in range(1, 16):
    d = sup.get(c)
    scope3.append({"category": c, "name": s3names[c], "status": screen.get(c, ("", ""))[0], "basis": screen.get(c, ("", ""))[1],
                   "tco2e": d["tco2e"] if d else 0.0, "method": d["method"] if d else "", "lines": d["lines"] if d else []})
# ledger
led = []
for r in wb["SCE AP Ledger"].iter_rows(min_row=6, values_only=True):
    if r[0] and str(r[0]).startswith("NP5-"):
        led.append({"invoice": r[0], "date": r[1], "entity": r[2], "supplier": r[3], "country": r[4], "description": r[5], "quantity": r[6], "unit": r[7],
                    "amount_usd": r[11], "naics": str(r[12]), "category": r[13], "factor_kg_per_2022usd": r[15], "tco2e": r[16], "key": r[19]})
purch = {}
for l in led:
    p = purch.setdefault(l["key"], {"key": l["key"], "description": l["description"], "category": l["category"], "naics": l["naics"], "amount_usd": 0.0, "tco2e": 0.0, "invoices": 0})
    p["amount_usd"] += l["amount_usd"]; p["tco2e"] += l["tco2e"]; p["invoices"] += 1
# countries
countries = []
for r in wb["SCE Countries"].iter_rows(min_row=31, max_row=266, values_only=True):
    countries.append({"iso3": r[0], "country": r[1], "population": r[2], "gifts": r[3], "grid_g_per_kwh": r[5], "grid_source": r[6],
                      "waste_data": bool(r[24]), "share_landfill_other": r[25], "share_combustion": r[26], "share_recycling": r[27],
                      "cat11_tco2e": r[28], "cat12_tco2e": r[29], "epr": r[30] or ""})
herd = [{"name": r[0], "tco2e": r[1], "enteric_ch4_kg": r[2], "manure_ch4_kg": r[3], "manure_n2o_kg": r[4]} for r in rows("SCE Reindeer", "A22:E29")]
eq = {r[1]: r[2] for r in rows(CS, "A28:C37")}
ent = [{"entity": r[0], "function": r[1], "ownership": r[2], "partner": r[3] or "", "operational_control": r[5]} for r in rows("SCE Entities", "A7:K15")]
checks = {r[1]: r[2] for r in rows(CS, "A19:C24")}
ad = {r[0]: r[1] for r in rows("SCE Activity Data", "A5:B46")}
fl = {r[0]: r[1] for r in rows("SCE Fleet", "A5:B29")}
fs = {r[0]: r[1] for r in rows("SCE Fire and SF6", "A5:B31")}
fr = {r[0]: r[1] for r in rows("SCE Franchises", "A5:B14")}
per_gift = {r[0]: (r[3], r[4], r[5]) for r in rows("SCE Countries", "A27:F27")}["kg CO2e per gift, by pathway"]
inv = {
    "meta": {"organization": "Santa Claus Enterprises", "fictional": True, "reporting_year": 2025, "base_year": 2025, "reporting_period": "2025-01-01 to 2025-12-31", "consolidation": v("SCE Entities", "B4"),
             "units": "metric tons CO2e", "gwp": "IPCC AR5, 100 year", "standards": ["GHG Protocol Corporate Standard", "GHG Protocol Scope 2 Guidance", "GHG Protocol Scope 3 Standard"],
             "calculator": "US EPA Simplified GHG Emissions Calculator (September 2024), extended", "workbook": os.path.basename(XLSM), "workbook_sha256": sha(XLSM),
             "exported_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "inventory_status": checks.get("Inventory status")},
    "totals": {"scope1": v(CS, "C9"), "scope2_location": v(CS, "C10"), "scope2_market": v(CS, "C11"), "scope3": v(CS, "C14"), "gross": v(CS, "C15"),
               "biogenic_co2_memo": v(CS, "C16"), "offsets_memo": v(CS, "C18"), "gifts": ad["Gifts per year"]},
    "scope1": scope1, "scope3": scope3,
    "equity_share": {"scope1": eq["Scope 1, equity share"], "scope2": eq["Scope 2, equity share"], "scope3": eq["Scope 3, equity share"], "gross": eq["Gross total, equity share"],
                     "difference_vs_operational": eq["Difference, equity share minus operational control"]},
    "entities": ent, "herd": herd,
    "purchases": sorted(purch.values(), key=lambda p: -p["tco2e"]),
    "drivers": {"elves": ad["Elves"], "electricity_mwh": ad["Electricity demand"], "heat_mwh": ad["Heat demand"], "coal_short_tons": ad["Coal burned"],
                "geothermal_share": ad["Geothermal share of energy demand"], "plant_rate_t_per_mwh": ad["Plant average emission rate (North_Pole_2)"],
                "warehouse_m2": ad["Warehouse floor area"], "freight_t": fl["Total freight, port to Pole"], "air_freight_t": fl["Air freight (electronics and batteries)"],
                "data_center_it_mw": fs["Data center IT load"], "hfc227ea_installed_kg": fs["HFC-227ea installed"], "firewood_short_tons": ad["Firewood burned"],
                "mall_santas": fr["Licensed mall Santas"], "kwh_per_grotto": fr["Electricity per grotto"],
                "cat12_kg_per_gift": {"recycled": per_gift[0], "landfilled": per_gift[1], "combusted": per_gift[2]},
                "naughty_nice_kg_per_person_check": ad["Data center IT energy per person per check"] * ad["Data center PUE"] * ad["Plant average emission rate (North_Pole_2)"]},
    "checks": checks,
    "countries": countries,
}
def table7(sheet, first, last):
    out = []
    for r in rows(sheet, "A%d:F%d" % (first, last)):
        if r[0] is None:
            continue
        out.append({"parameter": r[0], "value": r[1], "unit": r[2] or "", "status": r[3] or "", "data_quality": r[4] or "", "note": r[5] or ""})
    return out
inv["sheets"] = {
    "SCE Activity Data": table7("SCE Activity Data", 5, 46), "SCE Coal Mine Methane": table7("SCE Coal Mine Methane", 5, 14),
    "SCE Fleet": table7("SCE Fleet", 5, 29), "SCE Fire and SF6": table7("SCE Fire and SF6", 5, 31), "SCE Reindeer": table7("SCE Reindeer", 5, 18),
    "SCE Procurement": table7("SCE Procurement", 5, 66), "SCE Countries": table7("SCE Countries", 5, 15), "SCE Franchises": table7("SCE Franchises", 5, 14)}
inv["procurement"] = [{"key": r[0], "description": r[1], "naics": r[2], "category": r[3], "entity": r[4], "unit": r[5], "required_quantity": r[6], "price_usd": r[7],
                       "required_spend_usd": r[8], "ledger_quantity": r[9], "ledger_usd": r[10], "difference": r[11], "check": r[12]} for r in rows("SCE Procurement", "A70:M112")]
inv["materials"] = [{"material": r[0], "kg_per_gift": r[1], "epa_material": r[2], "recycled": r[3], "landfilled": r[4], "combusted": r[5]} for r in rows("SCE Countries", "A18:F26")]
hdr = [c for c in rows("SCE Mod Log", "A4:K4")[0]]
inv["mod_log"] = [dict(zip(hdr, r)) for r in wb["SCE Mod Log"].iter_rows(min_row=5, max_col=11, values_only=True) if r[0]]
inv["epa_coverage"] = [{"sheet": r[0], "status": r[1], "session": r[2], "note": r[3], "cells": r[4]} for r in rows("SCE EPA Coverage", "A5:E18") if r[0]]
inv["boundary_questions"] = [{"cell": r[0], "question": r[1], "answer": r[2], "reason": r[3]} for r in rows("SCE Boundary", "A5:D17") if r[0]]
inv["consolidated"] = [{"scope": r[0], "line": r[1], "value": r[2], "note": r[3]} for r in rows(CS, "A5:D24") if r[1]]
inv["equity_lines"] = [{"scope": r[0], "line": r[1], "value": r[2], "note": r[3]} for r in rows(CS, "A28:D37") if r[1]]
GBn = "SCE Gas Breakdown"
inv["gases"] = {"by_source": [{"source": r[0], "entity": r[1], "co2_t": r[2], "ch4_t": r[3], "n2o_t": r[4], "hfc227ea_t": r[5], "sf6_t": r[6], "tco2e": r[7], "cells": r[8]} for r in rows(GBn, "A6:I19")],
                "totals_t": dict(zip(["co2", "ch4", "n2o", "hfc227ea", "sf6", "tco2e"], rows(GBn, "C21:H21")[0])),
                "totals_tco2e": dict(zip(["co2", "ch4", "n2o", "hfc227ea", "sf6", "total"], rows(GBn, "C22:H22")[0])),
                "gwp": dict(zip(["co2", "ch4", "n2o", "hfc227ea", "sf6"], rows(GBn, "C23:G23")[0])), "check": v(GBn, "B26")}
inv["entity_view"] = [{"entity": r[0], "function": r[1], "ownership": r[2], "scope1": r[3], "scope3_cat1_6": r[4], "scope3_cat11_12_14": r[5], "total": r[6],
                       "electricity_from_np2_mwh": r[7], "embedded_t": r[8], "inc_operational": r[9], "inc_equity": r[10], "inc_financial": r[11]} for r in rows("SCE Entity View", "A6:L14")]
inv["uncertainty"] = {"lines": [{"id": r[0], "line": r[1], "tco2e": r[2], "lower": r[3], "upper": r[4], "lower_t": r[5], "upper_t": r[6], "data_quality": r[7], "driver": r[8], "improvement": r[9]} for r in rows("SCE Uncertainty", "A6:J21")],
                      "combined": {r[0]: {"tco2e": r[2], "lower": r[3], "upper": r[4]} for r in rows("SCE Uncertainty", "A23:E25")}}
inv["financial_control"] = {r[1]: r[2] for r in rows(CS, "A40:C44")}
inv["intensity"] = [{"metric": r[1], "value": r[2], "unit": r[3]} for r in rows(CS, "A48:D55")]
epr = []
for r in wb["SCE Countries"].iter_rows(min_row=31, max_row=266, values_only=True):
    epr.append({"iso3": r[0], "country": r[1], "gifts": r[3], "product_t": r[34], "packaging_t": r[35], "wrapping_t": r[36], "plastics_t": r[37], "electrical_t": r[38], "batteries_t": r[39],
                "epr_packaging": r[40] or "", "epr_weee": r[41] or "", "epr_batteries": r[42] or ""})
inv["epr"] = epr
json.dump(inv, open(os.path.join(OUT, "inventory.json"), "w", encoding="utf-8"), indent=1, default=str)
def wcsv(name, recs):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(recs[0].keys())); w.writeheader()
        for r in recs:
            w.writerow({k: (json.dumps(x) if isinstance(x, (list, dict)) else x) for k, x in r.items()})
wcsv("scope1.csv", scope1)
wcsv("scope3.csv", [{k: x for k, x in s.items() if k != "lines"} for s in scope3])
wcsv("countries.csv", countries)
wcsv("ledger.csv", led)
wcsv("herd.csv", herd)
print("exported", len(scope1), "scope 1 lines,", len(led), "invoices,", len(countries), "countries; gross", round(inv["totals"]["gross"]))
