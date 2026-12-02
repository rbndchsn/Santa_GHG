"""Add SCE sheets to a copy of the EPA Simplified GHG Emissions Calculator.

Edits the .xlsm package at the XML level so EPA macros, ActiveX controls and
data validation lists are preserved byte for byte. Usage:
    python3 build_epa_extended_v15.py <source.xlsm> <target.xlsm> <EPA CO2e factors CSV> <registers folder> <country data folder>

Decisions are read from the registers folder:
  SCE_MSI_Register_Inputs_v1.csv         every input value, status and note of the SCE sheets
  SCE_MSI_Register_EPAInputCells_v1.csv  every cell entered in an EPA sheet
  SCE_MSI_Register_EPACoverage_v1.csv    status of every EPA data entry sheet
The build stops with an error if a register line cannot be applied or an input has no register line.
"""
import re, sys, zipfile
from xml.sax.saxutils import escape

SRC, DST = sys.argv[1], sys.argv[2]
import csv as _rcsv, os as _ros
REG = sys.argv[4]
def _read(name):
    with open(_ros.path.join(REG, name), encoding="utf-8") as f:
        return list(_rcsv.DictReader(f))
REG_IN = _read("SCE_MSI_Register_Inputs_v1.csv")
REG_EPA = _read("SCE_MSI_Register_EPAInputCells_v1.csv")
REG_COV = _read("SCE_MSI_Register_EPACoverage_v1.csv")
_used = set()
def _num(v):
    try:
        x = float(v)
        return int(x) if x.is_integer() and "." not in v and "e" not in v.lower() else x
    except ValueError:
        return v
def apply_register(lst, sheet):
    """Replace value, status, data quality and note of every input row with the register line."""
    reg = {r["parameter"]: r for r in REG_IN if r["sheet"] == sheet}
    out = []
    for row in lst:
        label, val, style, unit, status, dq, note = row
        if style.startswith("in_"):
            assert label in reg, "No register line for input: %s / %s" % (sheet, label)
            r = reg[label]; _used.add((sheet, label))
            row = (label, _num(r["value"]), style, r["unit"], r["status"], r["data_quality"], r["note"])
        out.append(row)
    extra = set(reg) - {x[0] for x in lst}
    assert not extra, "Register lines with no matching input in %s: %s" % (sheet, extra)
    return out
DATE = "2026-12-01"

# ---------- style additions ----------
def add_styles(st):
    def bump(tag, items):
        m = re.search(r'<%s count="(\d+)"' % tag, st)
        n = int(m.group(1))
        return n, items
    out = st
    # fonts
    n_fonts = int(re.search(r'<fonts count="(\d+)"', out).group(1))
    new_fonts = ['<font><b/><sz val="14"/><color theme="1"/><name val="Calibri"/><family val="2"/><scheme val="minor"/></font>',
                 '<font><b/><sz val="11"/><color theme="1"/><name val="Calibri"/><family val="2"/><scheme val="minor"/></font>',
                 '<font><i/><sz val="10"/><color rgb="FF595959"/><name val="Calibri"/><family val="2"/><scheme val="minor"/></font>']
    F_TITLE, F_BOLD, F_NOTE = n_fonts, n_fonts + 1, n_fonts + 2
    out = re.sub(r'<fonts count="\d+"', '<fonts count="%d"' % (n_fonts + 3), out, 1)
    out = out.replace('</fonts>', ''.join(new_fonts) + '</fonts>', 1)
    # fills
    n_fills = int(re.search(r'<fills count="(\d+)"', out).group(1))
    new_fills = ['<fill><patternFill patternType="solid"><fgColor rgb="FFFCD5B4"/><bgColor indexed="64"/></patternFill></fill>',
                 '<fill><patternFill patternType="solid"><fgColor rgb="FFD9D9D9"/><bgColor indexed="64"/></patternFill></fill>',
                 '<fill><patternFill patternType="solid"><fgColor rgb="FFDDEBF7"/><bgColor indexed="64"/></patternFill></fill>']
    L_INPUT, L_HDR, L_TOTAL = n_fills, n_fills + 1, n_fills + 2
    out = re.sub(r'<fills count="\d+"', '<fills count="%d"' % (n_fills + 3), out, 1)
    out = out.replace('</fills>', ''.join(new_fills) + '</fills>', 1)
    # cellXfs
    n_xf = int(re.search(r'<cellXfs count="(\d+)"', out).group(1))
    al_wrap = '<alignment vertical="top" wrapText="1"/>'
    xfs = {
        "title": (0, F_TITLE, 0, ''),
        "hdr":   (0, F_BOLD, L_HDR, al_wrap),
        "text":  (0, 0, 0, al_wrap),
        "note":  (0, F_NOTE, 0, al_wrap),
        "in_n":  (3, 0, L_INPUT, ''),
        "in_d":  (4, 0, L_INPUT, ''),
        "in_g":  (0, 0, L_INPUT, ''),
        "in_p":  (9, 0, L_INPUT, ''),
        "c_n":   (3, 0, 0, ''),
        "c_d":   (4, 0, 0, ''),
        "c_g":   (0, 0, 0, ''),
        "c_p":   (9, 0, 0, ''),
        "tot":   (3, F_BOLD, L_TOTAL, ''),
        "bold":  (0, F_BOLD, 0, al_wrap),
    }
    ids, xml = {}, []
    for i, (k, (nf, f, fl, al)) in enumerate(xfs.items()):
        ids[k] = n_xf + i
        body = al if al else ''
        xml.append('<xf numFmtId="%d" fontId="%d" fillId="%d" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1"%s>%s</xf>'
                   % (nf, f, fl, ' applyAlignment="1"' if al else '', body))
    out = re.sub(r'<cellXfs count="\d+"', '<cellXfs count="%d"' % (n_xf + len(xfs)), out, 1)
    out = out.replace('</cellXfs>', ''.join(xml) + '</cellXfs>', 1)
    return out, ids

# ---------- sheet writer ----------
def col_letter(i):
    s = ''
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

def sheet_xml(rows, widths, S, tab="FFC00000"):
    """rows: list of (row_number, [ (col, value, style) ]) ; value str starting '=' is formula"""
    out = []
    maxc, maxr = 1, 1
    for rn, cells in rows:
        cx = []
        for col, val, sty in cells:
            ref = "%s%d" % (col_letter(col), rn)
            maxc, maxr = max(maxc, col), max(maxr, rn)
            s = S[sty]
            if val is None:
                cx.append('<c r="%s" s="%d"/>' % (ref, s))
            elif isinstance(val, str) and val.startswith('='):
                cx.append('<c r="%s" s="%d"><f>%s</f></c>' % (ref, s, escape(val[1:])))
            elif isinstance(val, (int, float)):
                cx.append('<c r="%s" s="%d"><v>%r</v></c>' % (ref, s, val))
            else:
                cx.append('<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, s, escape(str(val))))
        out.append('<row r="%d">%s</row>' % (rn, ''.join(cx)))
    cols = ''.join('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (i + 1, i + 1, w) for i, w in enumerate(widths))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheetPr><tabColor rgb="%s"/></sheetPr><dimension ref="A1:%s%d"/>'
            '<sheetViews><sheetView workbookViewId="0"/></sheetViews><sheetFormatPr defaultRowHeight="15"/>'
            '<cols>%s</cols><sheetData>%s</sheetData>'
            '<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/></worksheet>'
            % (tab, col_letter(maxc), maxr, cols, ''.join(out)))

def table(start_row, header, data, hdr="hdr"):
    """header: list of str; data: list of list of (value, style)"""
    rows = [(start_row, [(i + 1, h, hdr) for i, h in enumerate(header)])]
    for k, rec in enumerate(data):
        rows.append((start_row + 1 + k, [(i + 1, v, s) for i, (v, s) in enumerate(rec)]))
    return rows

AD = "'SCE Activity Data'"
P, A, C = "Placeholder", "Agreed", "Calculated"

# ---------- SCE Activity Data ----------
# (parameter, value, style, unit, status, data quality, note)
ad = [
 ("Gifts per year", 8.23e9, "in_n", "gifts", A, "Published statistic", "One gift per human (agreed 2026-12-01). UN World Population Prospects 2024, medium variant, mid 2025"),
 ("Gifts per elf hour", 1, "in_d", "gifts/elf hour", A, "Specification", "Agreed 2026-12-02: handcrafted with coal powered machinery"),
 ("Working hours per elf per year", 2000, "in_n", "hours", A, "Specification", "Agreed 2026-12-02"),
 ("Elves", "=B5/(B6*B7)", "c_n", "elves", C, "", "Gifts / (rate x hours)"),
 ("Product mass per gift", 0.8, "in_d", "kg", A, "Estimate", "Agreed 2026-12-02: all ages gift basket"),
 ("Packaging mass per gift", 0.25, "in_d", "kg", A, "Estimate", "Agreed 2026-12-02: mostly paperboard"),
 ("Wrapping mass per gift", 0.1, "in_d", "kg", A, "Estimate", "Agreed 2026-12-02: paper, ribbon, tag"),
 ("Workshop electricity per kg of product", 1.5, "in_d", "kWh/kg", A, "Estimate", "Agreed 2026-12-02: molding, machining, sewing, assembly, lighting; none on packaging and wrapping"),
 ("Data center IT energy per person per check", 0.25, "in_d", "kWh/person/check", A, "Estimate", "Agreed 2026-12-02"),
 ("Checks per year", 2, "in_n", "checks", A, "Specification", "Making a list, checking it twice"),
 ("Heat demand per elf", 3, "in_d", "MWh/elf/year", A, "Estimate", "Agreed 2026-12-02: 24 MWh per attached 8 elf dwelling plus workshop share"),
 ("Power station efficiency", 0.33, "in_p", "fraction", A, "Default", "Agreed 2026-12-02: older subcritical plant, HHV basis"),
 ("Boiler efficiency (heat)", 0.80, "in_p", "fraction", A, "Default", "Agreed 2026-12-02: older coal boilers, HHV basis"),
 ("Geothermal share of energy demand", 0.36, "in_p", "fraction", A, "Specification", "Agreed 2026-12-01"),
 ("Data center PUE", 1.1, "in_d", "ratio", A, "Estimate", "Agreed 2026-12-02: free polar cooling"),
 ("Electricity demand", "=B5*B9*B12/1000+B5*B13*B14*B19/1000", "c_n", "MWh", C, "", "Workshop (gifts x product kg x kWh/kg) plus data center (IT x PUE)"),
 ("Heat demand", "=B8*B15+B41", "c_n", "MWh", C, "", "Elves x heat per elf, plus warehouse heat (B41)"),
 ("Fuel energy before geothermal", "=B20/B16+B21/B17", "c_n", "MWh", C, "", "Electricity / plant efficiency + heat / boiler efficiency"),
 ("Coal energy after geothermal", "=B22*(1-B18)", "c_n", "MWh", C, "", "Fuel energy x (1 minus geothermal share)"),
 ("Coal energy", "=B23*3.412142", "c_n", "mmBtu", C, "", "1 MWh = 3.412142 mmBtu. Sum of B31 and B32"),
 ("Bituminous coal heat content", "='Heat Content'!D15", "c_g", "short ton/mmBtu", A, "Published default", "EPA Heat Content sheet, cell D15"),
 ("Coal burned", "=B24*B25", "c_n", "short tons", C, "", "Coal energy x heat content"),
 ("Change in coal stockpile", 0, "in_n", "short tons", A, "Specification", "Agreed 2026-12-02: no stockpile change in 2025"),
 ("Coal leaving the group", 0, "in_n", "short tons", A, "Specification", ""),
 ("Coal mined but not burned in group operations", "=B27+B28", "c_n", "short tons", C, "", "Stockpile change"),
 ("Total coal mined", "=B26+B29", "c_n", "short tons", C, "", "Mass balance: coal burned + stockpile change (no coal ever leaves the group). Feeds SCE Coal Mine Methane"),
 ("Coal for power station (North_Pole_2)", "=B20/B16*(1-B18)*3.412142", "c_n", "mmBtu", C, "", "Linked to EPA Stationary Combustion F16"),
 ("Coal for heating boilers (North_Pole_1)", "=B21/B17*(1-B18)*3.412142", "c_n", "mmBtu", C, "", "Elf village, workshop, bakery and warehouses. Linked to EPA Stationary Combustion F17"),
 ("Bituminous coal emission factor, CO2e", "='Emission Factors'!B18+'Emission Factors'!C18/1000*CH4_GWP+'Emission Factors'!D18/1000*N2O_GWP", "c_g", "kg CO2e/mmBtu", C, "", "EPA factors (CO2, CH4, N2O) with AR5 GWPs"),
 ("Plant average emission rate (North_Pole_2)", "=B31*B33/1000/B20", "c_g", "t CO2e/MWh", C, "", "Power station Scope 1 / electricity delivered (coal and geothermal). For entity level reports and equity share comparison"),
 ("Gift mass, total", "=B9+B10+B11", "c_g", "kg", C, "", "Product plus packaging plus wrapping"),
 ("Packaged gift volume", 0.009, "in_g", "m3/gift", A, "Estimate", "Agreed 2026-12-02: about 30 x 20 x 15 cm"),
 ("Warehouse rack height", 10, "in_n", "m", A, "Estimate", "Agreed 2026-12-02"),
 ("Usable share of warehouse floor", 0.5, "in_p", "fraction", A, "Estimate", "Agreed 2026-12-02: aisles and handling"),
 ("Warehouse floor area", "=B5*B36/(B37*B38)", "c_n", "m2", C, "", "Sized for the pre Christmas peak (full year of output in storage); about 15 km2"),
 ("Warehouse heat intensity", 100, "in_n", "kWh/m2/year", A, "Estimate", "Agreed 2026-12-02: frost protection at +5 C; about 0.5 W per m2 of floor per K x about 8,400 degree days (annual mean about -18 C)"),
 ("Warehouse heat demand", "=B39*B40/1000", "c_n", "MWh", C, "", "Supplied by the coal boilers (EPA source NP1-BLR); included in heat demand B21"),
 ("Elves per dwelling", 8, "in_n", "elves/dwelling", P, "", ""),
 ("Elf dwellings", "=B8/B42", "c_n", "dwellings", C, "", "Elves / elves per dwelling"),
 ("Firewood per dwelling", 0.1, "in_d", "short tons/dwelling/year", P, "", ""),
 ("Firewood burned", "=B43*B44", "c_n", "short tons", C, "", "Linked to EPA Stationary Combustion F18 (NP1-WOOD). Biogenic CO2 reported outside the scopes"),
 ("Elf village waste per elf", 0.25, "in_d", "t/elf/year", P, "", ""),
]
ad = apply_register(ad, "SCE Activity Data")
hdr7 = ["Parameter", "Value", "Unit", "Status", "Data quality", "Source or note"]
def rows7(lst):
    return [[(r[0], "text"), (r[1], r[2]), (r[3], "text"), (r[4], "text"), (r[5], "text"), (r[6], "text")] for r in lst]
rows = [(1, [(1, "SCE Activity Data", "title")]),
        (2, [(1, "Santa Claus Enterprises activity data. Orange cells are inputs. Status: Placeholder (proof of concept only), Agreed (reviewed in a joint session), Revised, Calculated.", "note")])]
rows += table(4, hdr7, rows7(ad))
sh_ad = (rows, [40, 18, 18, 13, 18, 70])

# ---------- SCE Coal Mine Methane ----------
cm = [
 ("Coal mined", "=%s!B30" % AD, "c_n", "short tons", C, "", "SCE Activity Data B30"),
 ("Coal mined", "=B5*0.90718474", "c_n", "metric tons", C, "", "Short tons to metric tons"),
 ("Mining emission factor (underground)", 18, "in_d", "m3 CH4/t", A, "Published default", "Agreed 2026-12-02 (Session 2.3): IPCC 2006 V2 Ch4, Tier 1 underground average (range 10 to 25); depth unknown (secret location)"),
 ("Post mining emission factor (underground)", 2.5, "in_d", "m3 CH4/t", A, "Published default", "Agreed 2026-12-02 (Session 2.3): IPCC 2006 V2 Ch4, Tier 1 underground average (range 0.9 to 4)"),
 ("CH4 density", 0.00067, "in_g", "t/m3", A, "Published default", "IPCC conversion factor at 20 C and 1 atm"),
 ("CH4 from mining", "=B6*B7*B9", "c_n", "t CH4", C, "", ""),
 ("CH4 from post mining", "=B6*B8*B9", "c_n", "t CH4", C, "", ""),
 ("Total CH4", "=B10+B11", "c_n", "t CH4", C, "", "No recovery, flaring or utilization in 2025 (agreed 2026-12-02). Santa intends to capture mine methane when conditions allow"),
 ("GWP CH4", "=CH4_GWP", "c_g", "", A, "Published default", "EPA workbook named range CH4_GWP (AR5)"),
 ("Coal mine methane", "=B12*B13", "tot", "t CO2e", C, "", "Scope 1 fugitive. Feeds SCE Consolidated Summary"),
]
cm = apply_register(cm, "SCE Coal Mine Methane")
rows = [(1, [(1, "SCE Coal Mine Methane", "title")]),
        (2, [(1, "Scope 1 fugitive methane from Santa's underground coal mine (secret location). Not covered by the EPA calculator.", "note")])]
rows += table(4, hdr7, rows7(cm))
sh_cm = (rows, [42, 18, 14, 13, 18, 75])

# ---------- SCE Reindeer ----------
REINDEER = ["Dasher", "Dancer", "Prancer", "Vixen", "Comet", "Cupid", "Donder", "Blitzen"]
rd = [
 ("Reindeer herd", 8, "in_n", "head", P, "", ""),
 ("Enteric fermentation emission factor", 19.9, "in_d", "kg CH4/head/yr", P, "", ""),
 ("Manure management CH4 emission factor", 0.22, "in_d", "kg CH4/head/yr", P, "", ""),
 ("Average live weight", 100, "in_n", "kg", P, "", ""),
 ("Nitrogen excretion rate", 0.23, "in_d", "kg N/1000 kg animal mass/day", P, "", ""),
 ("Direct N2O emission factor, solid storage", 0.005, "in_g", "kg N2O-N/kg N", P, "", ""),
 ("GWP CH4", "=CH4_GWP", "c_g", "", A, "Published default", "EPA workbook named range CH4_GWP (AR5)"),
 ("GWP N2O", "=N2O_GWP", "c_g", "", A, "Published default", "EPA workbook named range N2O_GWP (AR5)"),
 ("Enteric CH4 per reindeer", "=B6/1000", "c_g", "t CH4", C, "", ""),
 ("Manure CH4 per reindeer", "=B7/1000", "c_g", "t CH4", C, "", ""),
 ("Nitrogen excreted per reindeer", "=B8/1000*B9*365", "c_d", "kg N/yr", C, "", "Live weight x excretion rate x 365"),
 ("Manure N2O per reindeer", "=B15*B10*44/28/1000", "c_g", "t N2O", C, "", "N excreted x EF x 44/28"),
 ("Footprint per reindeer", "=(B13+B14)*B11+B16*B12", "c_d", "t CO2e", C, "", "Enteric and manure CH4, manure N2O"),
 ("Reindeer emissions", "=B17*B5", "tot", "t CO2e", C, "", "Scope 1 (owned livestock, North_Pole_7 LLC). Feeds SCE Consolidated Summary. Feed is Scope 3 category 1"),
]
rd = apply_register(rd, "SCE Reindeer")
rows = [(1, [(1, "SCE Reindeer", "title")]),
        (2, [(1, "Scope 1 emissions from Santa's eight reindeer, named in A Visit from St. Nicholas (1823). Not covered by the EPA calculator. Delivery night adds no emissions: magic has no emission factor.", "note")])]
rows += table(4, hdr7, rows7(rd))
rows.append((20, [(1, "Footprint by reindeer", "bold")]))
rows.append((21, [(1, "Reindeer", "hdr"), (2, "t CO2e per year", "hdr"), (3, "Enteric CH4 (kg)", "hdr"), (4, "Manure CH4 (kg)", "hdr"), (5, "Manure N2O (kg)", "hdr")]))
for k, nm in enumerate(REINDEER):
    rr = 22 + k
    rows.append((rr, [(1, nm, "text"), (2, "=$B$17", "c_d"), (3, "=$B$13*1000", "c_d"), (4, "=$B$14*1000", "c_d"), (5, "=$B$16*1000", "c_d")]))
rows.append((22 + len(REINDEER), [(1, "Herd total", "bold"), (2, "=SUM(B22:B%d)" % (21 + len(REINDEER)), "tot")]))
rows.append((23 + len(REINDEER), [(1, "Check: named reindeer = herd", "bold"), (2, '=IF(COUNTA(A22:A%d)=B5,"OK","MISMATCH")' % (21 + len(REINDEER)), "bold")]))
sh_rd = (rows, [44, 18, 18, 16, 18, 80])

# ---------- SCE Fleet ----------
fl = [
 ("Gift materials freight", "=%s!B5*%s!B35/1000" % (AD, AD), "c_n", "t", C, "", "Gifts x gift mass (product, packaging, wrapping)"),
 ("Production scrap share", 0.05, "in_p", "fraction", P, "", ""),
 ("Production scrap freight", "=B5*B6", "c_n", "t", C, "", "Extra material bought, shipped and later wasted"),
 ("Elf food per elf", 0.4, "in_d", "t/elf/year", P, "", ""),
 ("Elf food freight", "=%s!B8*B8" % AD, "c_n", "t", C, "", "Elves x food per elf"),
 ("Ground diesel freight", 70000, "in_n", "t", P, "", ""),
 ("Other supplies freight", 300000, "in_n", "t", P, "", ""),
 ("Total freight, port to Pole", "=B5+B7+B9+B10+B11", "tot", "t", C, "", "Coal is not freight: mined at the Pole"),
 ("Electronics and batteries share of product mass", 0.10, "in_p", "fraction", P, "", ""),
 ("Air freight (electronics and batteries)", "=%s!B5*%s!B9*B13/1000" % (AD, AD), "c_n", "t", C, "", "Gifts x product mass x electronics share"),
 ("Sea freight (icebreakers)", "=B12-B14", "c_n", "t", C, "", "Total freight minus air freight"),
 ("Icebreaker route distance", 1500, "in_n", "km", P, "", ""),
 ("Air route distance", 1300, "in_n", "km", P, "", ""),
 ("Icebreaker fuel intensity", 10, "in_d", "g fuel/tonne km", P, "", ""),
 ("Aircraft fuel intensity", 0.25, "in_d", "kg fuel/tonne km", P, "", ""),
 ("Icebreaker fuel (marine gas oil)", "=B15*B16*B18/1000000", "c_n", "t", C, "", "Sea freight x distance x intensity"),
 ("Aircraft fuel (jet fuel)", "=B14*B17*B19/1000", "c_n", "t", C, "", "Air freight x distance x intensity"),
 ("Marine gas oil density", 3.22, "in_d", "kg/gallon", P, "", ""),
 ("Jet fuel density", 3.03, "in_d", "kg/gallon", P, "", ""),
 ("Diesel density", 3.18, "in_d", "kg/gallon", P, "", ""),
 ("Icebreaker fuel", "=B20*1000/B22", "c_n", "gallons", C, "", "Linked to EPA Mobile Sources F23 (NP6-ICE)"),
 ("Aircraft fuel", "=B21*1000/B23", "c_n", "gallons", C, "", "Linked to EPA Mobile Sources F24 (NP6-AIR)"),
 ("Mining equipment share of ground diesel", 0.30, "in_p", "fraction", P, "", ""),
 ("Mining equipment diesel", "=B10*B27*1000/B24", "c_n", "gallons", C, "", "Linked to EPA Mobile Sources F25 (NP3-MIN)"),
 ("Snowplows and snowmobiles diesel", "=B10*(1-B27)*1000/B24", "c_n", "gallons", C, "", "Linked to EPA Mobile Sources F26 (NP1-SNW)"),
]
fl = apply_register(fl, "SCE Fleet")
rows = [(1, [(1, "SCE Fleet", "title")]),
        (2, [(1, "Fleet fuel derived from freight demand (Session 2.4): freight from the Arctic drop off port to the Pole x distance x fuel intensity. Fuel volumes feed EPA Mobile Sources. Fuel purchases in the SCE AP Ledger are reconciled to these volumes (Session 2.8).", "note")])]
rows += table(4, hdr7, rows7(fl))
sh_fl = (rows, [44, 18, 16, 13, 18, 70])

# ---------- CPI-U of the reporting year, from the register ----------
def _cpi_reg():
    for r in REG_IN:
        if r["sheet"] == "SCE EEIO Factors" and r["parameter"] == "CPI-U reporting year average":
            _used.add((r["sheet"], r["parameter"]))
            return float(r["value"])
    raise KeyError("CPI-U reporting year average missing from the input register")

# ---------- SCE EEIO Factors ----------
import csv as _csv
EF_CSV = sys.argv[3]
ef_rows = list(_csv.DictReader(open(EF_CSV, encoding="utf-8-sig")))
EF_FIRST = 9
EF_LAST = EF_FIRST + len(ef_rows) - 1
EFS = "'SCE EEIO Factors'"
rows = [(1, [(1, "SCE EEIO Factors", "title")]),
        (2, [(1, "US EPA Supply Chain GHG Emission Factors v1.3 by NAICS-6 (DOI 10.23719/1531143), kg CO2e per 2022 USD, purchaser price. Copied unchanged from emission_factor_V1 (SHA-256 6025a14c...c002f).", "note")]),
        (4, [(1, "CPI-U 2022 annual average", "text"), (2, 292.655, "c_d"), (3, "BLS", "text")]),
        (5, [(1, "CPI-U 2025 annual average (reporting year)", "text"), (2, _cpi_reg(), "in_d"), (3, "BLS, published January 2026 (register: SCE EEIO Factors, CPI-U reporting year average)", "text")]),
        (6, [(1, "Deflator, 2025 USD to 2022 USD", "bold"), (2, "=B4/B5", "c_g"), (3, "Applied to every ledger line", "text")])]
hdr = ["2017 NAICS Code", "2017 NAICS Title", "GHG", "Unit", "Factor without margins", "Margins", "Factor with margins", "USEEIO code"]
rows.append((EF_FIRST - 1, [(i + 1, h, "hdr") for i, h in enumerate(hdr)]))
for k, r in enumerate(ef_rows):
    rn = EF_FIRST + k
    rows.append((rn, [(1, r["2017 NAICS Code"], "text"), (2, r["2017 NAICS Title"], "text"), (3, r["GHG"], "text"), (4, r["Unit"], "text"),
                      (5, float(r["Supply Chain Emission Factors without Margins"]), "c_g"), (6, float(r["Margins of Supply Chain Emission Factors"]), "c_g"),
                      (7, float(r["Supply Chain Emission Factors with Margins"]), "c_g"), (8, r["Reference USEEIO Code"], "text")]))
sh_ef = (rows, [12, 55, 10, 32, 14, 10, 14, 12])

# ---------- register value helper ----------
def RV(sheet, param):
    for r in REG_IN:
        if r["sheet"] == sheet and r["parameter"] == param:
            return float(r["value"])
    raise KeyError((sheet, param))
D_ = "Delegated"
FL = "'SCE Fleet'"
FS = "'SCE Fire and SF6'"
PR = "'SCE Procurement'"
CN = "'SCE Countries'"
FR = "'SCE Franchises'"

# ---------- SCE Fire and SF6 ----------
fs = [
 ("Data center IT load", "=%s!B5*%s!B13*%s!B14/1000/8760" % (AD, AD, AD), "c_n", "MW", C, "", "IT energy (people x kWh per person per check x checks) / 8,760 hours"),
 ("IT power density of data halls", 1.5, "in_d", "kW/m2", P, "", ""),
 ("Data hall floor area", "=B5*1000/B6", "c_n", "m2", C, "", ""),
 ("Data hall ceiling height", 4, "in_d", "m", P, "", ""),
 ("Protected volume", "=B7*B8", "c_n", "m3", C, "", "Total flooding of all data halls"),
 ("HFC-227ea design quantity", 0.55, "in_d", "kg/m3", P, "", ""),
 ("HFC-227ea installed", "=B9*B10", "c_n", "kg", C, "", ""),
 ("Annual recharge rate, fixed systems", "=Fixed_FireLeakRate", "c_p", "fraction/year", A, "Published default", "EPA Fire Suppression B108 (EPA leak rate for fixed systems), used as the annual recharge"),
 ("HFC-227ea recharge", "=B11*B12", "c_n", "kg", C, "", ""),
 ("HFC-227ea recharge (lb)", "=B13/kg_per_lb", "c_n", "lb", C, "", "Linked to EPA Fire Suppression E52 (Option 2, existing units recharge)"),
 ("Mine CO2 system capacity", 50000, "in_n", "kg", P, "", ""),
 ("Power station CO2 system capacity", 20000, "in_n", "kg", P, "", ""),
 ("CO2 recharge", "=(B15+B16)*B12", "c_n", "kg", C, "", ""),
 ("CO2 recharge (lb)", "=B17/kg_per_lb", "c_n", "lb", C, "", "Linked to EPA Fire Suppression E48"),
 ("Fire suppression emissions (EPA)", "='Fire Suppression'!F115", "tot", "t CO2e", C, "", "EPA Fire Suppression F115, included in EPA Summary G35 and G40"),
 ("of which data center (North_Pole_4)", "=B13*'Emission Factors'!C385/1000", "c_n", "t CO2e", C, "", "HFC-227ea GWP 3,350 (EPA Emission Factors C385, AR5)"),
 ("of which mine (North_Pole_3)", "=B15*B12/1000", "c_n", "t CO2e", C, "", ""),
 ("of which power station (North_Pole_2)", "=B16*B12/1000", "c_n", "t CO2e", C, "", ""),
 ("SF6 nameplate, power station switchgear", 5000, "in_n", "kg", P, "", ""),
 ("SF6 nameplate, data center substation", 1000, "in_n", "kg", P, "", ""),
 ("SF6 annual leak rate", 0.01, "in_p", "fraction/year", P, "", ""),
 ("GWP SF6", "='Emission Factors'!C393", "c_g", "", A, "Published default", "EPA Emission Factors C393 (AR5)"),
 ("SF6, power station (North_Pole_2)", "=B23*B25*B26/1000", "c_n", "t CO2e", C, "", ""),
 ("SF6, data center (North_Pole_4)", "=B24*B25*B26/1000", "c_n", "t CO2e", C, "", ""),
 ("SF6 from electrical equipment", "=B27+B28", "tot", "t CO2e", C, "", "Scope 1 fugitive; no SF6 equipment sheet in the EPA calculator. Feeds SCE Consolidated Summary"),
 ("Agent and SF6 refill purchased", "=B13+(B23+B24)*B25", "c_n", "kg", C, "", "HFC-227ea recharge plus SF6 top up; reconciled to the SCE AP Ledger (SCE Procurement line L20)"),
 ("Check: EPA total = sum of sources", '=IF(ABS(B19-B20-B21-B22)<0.5,"OK","CHECK")', "bold", "", C, "", ""),
]
fs = apply_register(fs, "SCE Fire and SF6")
rows = [(1, [(1, "SCE Fire and SF6", "title")]),
        (2, [(1, "Scope 1 fugitive gases (Session 2.6). Fire suppression enters the EPA Fire Suppression sheet with Option 2 (simplified material balance, recharge). SF6 from switchgear is supplemental. Option 3 (screening) is not used: its lb results are added to a metric ton total without conversion (EPA F115).", "note")])]
rows += table(4, hdr7, rows7(fs))
sh_fs = (rows, [44, 18, 14, 13, 18, 80])
IT_MW = RV("SCE Activity Data", "Gifts per year") * RV("SCE Activity Data", "Data center IT energy per person per check") * RV("SCE Activity Data", "Checks per year") / 1000 / 8760
HFC_KG = IT_MW * 1000 / RV("SCE Fire and SF6", "IT power density of data halls") * RV("SCE Fire and SF6", "Data hall ceiling height") * RV("SCE Fire and SF6", "HFC-227ea design quantity")
REFILL_KG = HFC_KG * 0.035 + (RV("SCE Fire and SF6", "SF6 nameplate, power station switchgear") + RV("SCE Fire and SF6", "SF6 nameplate, data center substation")) * RV("SCE Fire and SF6", "SF6 annual leak rate")

# ---------- SCE Procurement ----------
PRI = ["plastics resin", "sawn lumber", "woven fabrics", "paper", "batteries", "printed circuit assemblies", "semiconductors", "steel", "paints", "folding paperboard boxes", "wrapping paper and ribbon", "bakery products", "fluid milk", "fresh vegetables", "prepared meals", "confectionery", "elf uniform", "reindeer hay and feed", "firewood", "fire suppression agent and SF6", "marine gas oil", "jet fuel", "diesel", "server", "ocean freight", "trucking to port", "port handling", "materials recovery", "landfill"]
SPD = ["Legal services", "Property and casualty insurance", "Accounting services", "Naughty or Nice software development", "Off site backup hosting", "Machinery maintenance and spare parts", "Mining machinery", "Elf housing renovation", "Turbine generator overhaul", "New icebreaker progress payment", "Commercial airfare", "Hotels"]
pin = [(p, 0, "in_p", "", P, "", "") for p in ["Plastics share of product mass", "Wood share of product mass", "Textiles share of product mass", "Paper share of product mass", "Metal share of product mass", "Paint share of product mass"]]
pin += [("Electronics and batteries share of product mass", "=%s!B13" % FL, "c_p", "fraction", A, "Estimate", "SCE Fleet B13 (agreed product material mix)"),
        ("Check: material shares sum to 1", '=IF(ABS(SUM(B5:B11)-1)<0.0001,"OK","CHECK")', "bold", "", C, "", "")]
pin += [(p, 0, "in_d", "", P, "", "") for p in ["Batteries share of electronics mass", "Printed circuit assemblies share of electronics mass", "Semiconductors share of electronics mass", "Bakery share of elf food", "Dairy share of elf food", "Vegetables share of elf food", "Prepared meals share of elf food", "Confectionery share of elf food", "Uniforms per elf per year", "Reindeer feed per head per day", "Server power", "Server replacement cycle", "Share of production scrap recycled"]]
pin += [("Price: " + p, 0, "in_n", "", P, "", "") for p in PRI]
pin += [("Spend: " + p, 0, "in_n", "", P, "", "") for p in SPD]
pin = apply_register(pin, "SCE Procurement")
PROW = {r[0]: 5 + i for i, r in enumerate(pin)}
def pc(name):
    return "$B$%d" % PROW[name]
def pv(name):
    return RV("SCE Procurement", name)
g = RV("SCE Activity Data", "Gifts per year"); scrap = RV("SCE Fleet", "Production scrap share")
elves = g / (RV("SCE Activity Data", "Gifts per elf hour") * RV("SCE Activity Data", "Working hours per elf per year"))
prod_t = g * RV("SCE Activity Data", "Product mass per gift") * (1 + scrap) / 1000
el = RV("SCE Fleet", "Electronics and batteries share of product mass")
food = elves * RV("SCE Fleet", "Elf food per elf")
b5 = g * (RV("SCE Activity Data", "Product mass per gift") + RV("SCE Activity Data", "Packaging mass per gift") + RV("SCE Activity Data", "Wrapping mass per gift")) / 1000
b7 = b5 * scrap; b9 = food; b10 = RV("SCE Fleet", "Ground diesel freight"); b11 = RV("SCE Fleet", "Other supplies freight")
b12 = b5 + b7 + b9 + b10 + b11; b14 = g * RV("SCE Activity Data", "Product mass per gift") * el / 1000; b15 = b12 - b14
gal_mgo = b15 * RV("SCE Fleet", "Icebreaker route distance") * RV("SCE Fleet", "Icebreaker fuel intensity") / 1e6 * 1000 / RV("SCE Fleet", "Marine gas oil density")
gal_jet = b14 * RV("SCE Fleet", "Air route distance") * RV("SCE Fleet", "Aircraft fuel intensity") / 1000 * 1000 / RV("SCE Fleet", "Jet fuel density")
msh = RV("SCE Fleet", "Mining equipment share of ground diesel")
gal_min = b10 * msh * 1000 / RV("SCE Fleet", "Diesel density"); gal_snw = b10 * (1 - msh) * 1000 / RV("SCE Fleet", "Diesel density")
wood_st = elves / RV("SCE Activity Data", "Elves per dwelling") * RV("SCE Activity Data", "Firewood per dwelling")
PT = "%s!$B$5*%s!$B$9*(1+%s!$B$6)/1000" % (AD, AD, FL)
NP = ["Santa Claus Enterprises"] + ["North_Pole_%d LLC" % i for i in range(1, 9)]
# key, description, NAICS, category, receiving entity, unit, Excel quantity, Python quantity, price parameter (None = USD line), suppliers, invoices per supplier
LINES = [
 ("L01", "Polypropylene and ABS resin", "325211", 1, NP[1], "t", PT + "*" + pc("Plastics share of product mass"), prod_t * pv("Plastics share of product mass"), "plastics resin", [("Jingle Resins GmbH", "Germany"), ("Frostline Polymers Inc.", "USA"), ("Snowdrift Plastics Ltd.", "Canada")], 4),
 ("L02", "Sawn lumber (birch, pine)", "321113", 1, NP[1], "t", PT + "*" + pc("Wood share of product mass"), prod_t * pv("Wood share of product mass"), "sawn lumber", [("Pinecone Lumber Co-op", "Canada"), ("Nordic Needle Sawmills AB", "Sweden"), ("Timberline Toyworks Supply", "USA")], 4),
 ("L03", "Woven fabrics (plush, felt, cotton)", "313210", 1, NP[1], "t", PT + "*" + pc("Textiles share of product mass"), prod_t * pv("Textiles share of product mass"), "woven fabrics", [("Sugarplum Textiles S.p.A.", "Italy"), ("Velveteen Mills Inc.", "USA")], 4),
 ("L04", "Paper for books, games and puzzles", "322121", 1, NP[1], "t", PT + "*" + pc("Paper share of product mass"), prod_t * pv("Paper share of product mass"), "paper", [("Glacier Paper Oy", "Finland"), ("Quill and Holly Paper Mills Inc.", "USA")], 4),
 ("L05", "Rechargeable batteries", "335911", 1, NP[1], "t", PT + "*" + pc("Electronics and batteries share of product mass") + "*" + pc("Batteries share of electronics mass"), prod_t * el * pv("Batteries share of electronics mass"), "batteries", [("Sparkplug Cells Inc.", "USA"), ("Aurora Battery GmbH", "Germany")], 4),
 ("L06", "Printed circuit assemblies", "334418", 1, NP[1], "t", PT + "*" + pc("Electronics and batteries share of product mass") + "*" + pc("Printed circuit assemblies share of electronics mass"), prod_t * el * pv("Printed circuit assemblies share of electronics mass"), "printed circuit assemblies", [("Circuit Elf Assembly Inc.", "USA"), ("Lumen Board Works Ltd.", "Canada")], 4),
 ("L07", "Semiconductors for electronic toys", "334413", 1, NP[1], "t", PT + "*" + pc("Electronics and batteries share of product mass") + "*" + pc("Semiconductors share of electronics mass"), prod_t * el * pv("Semiconductors share of electronics mass"), "semiconductors", [("Gumdrop Semiconductors Inc.", "USA"), ("Twinkle Chips GmbH", "Germany")], 4),
 ("L08", "Steel (axles, springs, fasteners)", "331110", 1, NP[1], "t", PT + "*" + pc("Metal share of product mass"), prod_t * pv("Metal share of product mass"), "steel", [("Sleigh Runner Steel Corp.", "USA")], 4),
 ("L09", "Paints and coatings (non toxic)", "325510", 1, NP[1], "t", PT + "*" + pc("Paint share of product mass"), prod_t * pv("Paint share of product mass"), "paints", [("Holly Paints Inc.", "USA"), ("Ribbon Coatings Ltd.", "Canada")], 2),
 ("L10", "Folding paperboard gift boxes", "322212", 1, NP[1], "t", "%s!$B$5*%s!$B$10*(1+%s!$B$6)/1000" % (AD, AD, FL), g * RV("SCE Activity Data", "Packaging mass per gift") * (1 + scrap) / 1000, "folding paperboard boxes", [("Tinsel Board Mills Inc.", "USA"), ("Glacier Carton Oy", "Finland")], 4),
 ("L11", "Wrapping paper, ribbon and tags", "322299", 1, NP[1], "t", "%s!$B$5*%s!$B$11*(1+%s!$B$6)/1000" % (AD, AD, FL), g * RV("SCE Activity Data", "Wrapping mass per gift") * (1 + scrap) / 1000, "wrapping paper and ribbon", [("Bow and Ribbon Converters Inc.", "USA"), ("Mistletoe Paper Co.", "Canada")], 4),
 ("L12", "Bakery products for elf kitchens", "311812", 1, NP[1], "t", "%s!$B$9*%s" % (FL, pc("Bakery share of elf food")), food * pv("Bakery share of elf food"), "bakery products", [("Gingerbread Foods Inc.", "USA")], 4),
 ("L13", "Fluid milk for elf kitchens", "311511", 1, NP[1], "t", "%s!$B$9*%s" % (FL, pc("Dairy share of elf food")), food * pv("Dairy share of elf food"), "fluid milk", [("Eggnog Dairy Co-op", "Canada")], 4),
 ("L14", "Fresh vegetables", "111219", 1, NP[1], "t", "%s!$B$9*%s" % (FL, pc("Vegetables share of elf food")), food * pv("Vegetables share of elf food"), "fresh vegetables", [("Greenhouse Garland Farms", "Canada")], 4),
 ("L15", "Prepared meals for elf kitchens", "311991", 1, NP[1], "t", "%s!$B$9*%s" % (FL, pc("Prepared meals share of elf food")), food * pv("Prepared meals share of elf food"), "prepared meals", [("Hearth and Kettle Foods Inc.", "USA")], 4),
 ("L16", "Candy and confectionery", "311340", 1, NP[1], "t", "%s!$B$9*%s" % (FL, pc("Confectionery share of elf food")), food * pv("Confectionery share of elf food"), "confectionery", [("Candycane Confections Inc.", "USA")], 4),
 ("L17", "Elf uniforms and red suits", "315210", 1, NP[1], "uniforms", "%s!$B$8*%s" % (AD, pc("Uniforms per elf per year")), elves * pv("Uniforms per elf per year"), "elf uniform", [("Stocking Stitch Apparel Inc.", "USA")], 2),
 ("L18", "Hay and feed pellets for reindeer", "111940", 1, NP[7], "t", "'SCE Reindeer'!$B$5*%s*365/1000" % pc("Reindeer feed per head per day"), RV("SCE Reindeer", "Reindeer herd") * pv("Reindeer feed per head per day") * 365 / 1000, "reindeer hay and feed", [("Icicle Hay Farm", "Canada")], 1),
 ("L19", "Firewood (Yule logs)", "113310", 1, NP[1], "t", "%s!$B$45*0.90718474" % AD, wood_st * 0.90718474, "firewood", [("Birch Bough Firewood Co.", "Canada")], 1),
 ("L20", "Fire suppression agent (HFC-227ea) and SF6 refills", "325120", 1, NP[4], "kg", "%s!$B$30" % FS, REFILL_KG, "fire suppression agent and SF6", [("Snowflake Specialty Gases Inc.", "USA")], 1),
 ("L21", "Legal services (letters are not contracts opinion)", "541110", 1, NP[0], "USD", pc("Spend: Legal services"), pv("Spend: Legal services"), None, [("Stocking and Stuff LLP", "USA")], 1),
 ("L22", "Property and casualty insurance (sleigh, mine)", "524126", 1, NP[0], "USD", pc("Spend: Property and casualty insurance"), pv("Spend: Property and casualty insurance"), None, [("Candycane Mutual Insurance", "USA")], 1),
 ("L23", "Accounting services", "541211", 1, NP[0], "USD", pc("Spend: Accounting services"), pv("Spend: Accounting services"), None, [("Ledger and Lights CPAs", "USA")], 1),
 ("L24", "Naughty or Nice software development", "541511", 1, NP[4], "USD", pc("Spend: Naughty or Nice software development"), pv("Spend: Naughty or Nice software development"), None, [("Wreath Software Inc.", "USA")], 2),
 ("L25", "Off site backup hosting", "518210", 1, NP[4], "USD", pc("Spend: Off site backup hosting"), pv("Spend: Off site backup hosting"), None, [("Snowglobe Cloud Inc.", "USA")], 2),
 ("L26", "Machinery maintenance and spare parts", "811310", 1, NP[2], "USD", pc("Spend: Machinery maintenance and spare parts"), pv("Spend: Machinery maintenance and spare parts"), None, [("Nutcracker Machinery Inc.", "USA"), ("Chimney Sweep Turbines GmbH", "Germany")], 2),
 ("L27", "Servers for the Naughty or Nice data center", "334111", 2, NP[4], "servers", "%s!$B$5*1000/%s/%s" % (FS, pc("Server power"), pc("Server replacement cycle")), IT_MW * 1000 / pv("Server power") / pv("Server replacement cycle"), "server", [("Gumdrop Computing Inc.", "USA")], 2),
 ("L28", "Mining machinery", "333131", 2, NP[3], "USD", pc("Spend: Mining machinery"), pv("Spend: Mining machinery"), None, [("Nutcracker Machinery Inc.", "USA")], 1),
 ("L29", "Elf housing renovation", "236118", 2, NP[1], "USD", pc("Spend: Elf housing renovation"), pv("Spend: Elf housing renovation"), None, [("Yule Log Construction Ltd.", "Canada")], 2),
 ("L30", "Turbine generator overhaul", "333611", 2, NP[2], "USD", pc("Spend: Turbine generator overhaul"), pv("Spend: Turbine generator overhaul"), None, [("Chimney Sweep Turbines GmbH", "Germany")], 1),
 ("L31", "New icebreaker (progress payment)", "336611", 2, NP[6], "USD", pc("Spend: New icebreaker progress payment"), pv("Spend: New icebreaker progress payment"), None, [("Sleighbell Shipyards Oy", "Finland")], 1),
 ("L32", "Marine gas oil for icebreakers", "324110", 3, NP[6], "gallons", "%s!$B$25" % FL, gal_mgo, "marine gas oil", [("Frostbite Fuels Inc.", "USA")], 4),
 ("L33", "Jet fuel for leased cargo aircraft", "324110", 3, NP[6], "gallons", "%s!$B$26" % FL, gal_jet, "jet fuel", [("Frostbite Fuels Inc.", "USA")], 4),
 ("L34", "Diesel for mining equipment", "324110", 3, NP[3], "gallons", "%s!$B$28" % FL, gal_min, "diesel", [("Frostbite Fuels Inc.", "USA")], 4),
 ("L35", "Diesel for snowplows and snowmobiles", "324110", 3, NP[1], "gallons", "%s!$B$29" % FL, gal_snw, "diesel", [("Frostbite Fuels Inc.", "USA")], 4),
 ("L36", "Ocean freight to the Arctic drop off port", "483111", 4, NP[5], "t", "%s!$B$12-%s!$B$10" % (FL, FL), b12 - b10, "ocean freight", [("Polar Bear Freight Lines", "Canada"), ("Sleighbell Shipping Co.", "USA")], 4),
 ("L37", "Trucking from suppliers to ports of loading", "484121", 4, NP[5], "t", "%s!$B$12-%s!$B$10" % (FL, FL), b12 - b10, "trucking to port", [("Reindeer Road Haulage Inc.", "USA")], 4),
 ("L38", "Port handling and transshipment at the drop off port", "488310", 4, NP[5], "t", "%s!$B$12-%s!$B$10" % (FL, FL), b12 - b10, "port handling", [("Drop Off Port Services Ltd.", "Not disclosed")], 4),
 ("L39", "Recycling of production scrap", "562920", 5, NP[5], "t", "%s!$B$7*%s" % (FL, pc("Share of production scrap recycled")), b7 * pv("Share of production scrap recycled"), "materials recovery", [("Snowplow Waste Services", "Canada")], 2),
 ("L40", "Landfill of production scrap", "562212", 5, NP[5], "t", "%s!$B$7*(1-%s)" % (FL, pc("Share of production scrap recycled")), b7 * (1 - pv("Share of production scrap recycled")), "landfill", [("Snowplow Waste Services", "Canada")], 2),
 ("L41", "Landfill of elf village waste", "562212", 5, NP[5], "t", "%s!$B$8*%s!$B$46" % (AD, AD), elves * RV("SCE Activity Data", "Elf village waste per elf"), "landfill", [("Snowplow Waste Services", "Canada")], 2),
 ("L42", "Commercial airfare (elf supplier visits)", "481111", 6, NP[5], "USD", pc("Spend: Commercial airfare"), pv("Spend: Commercial airfare"), None, [("Northern Lights Travel", "USA")], 1),
 ("L43", "Hotels (elf supplier visits)", "721110", 6, NP[5], "USD", pc("Spend: Hotels"), pv("Spend: Hotels"), None, [("Northern Lights Travel", "USA")], 1),
]
_naics = {r["2017 NAICS Code"] for r in _csv.DictReader(open(sys.argv[3], encoding="utf-8-sig"))}
for ln in LINES:
    assert ln[2] in _naics, "NAICS %s not in EPA factor table" % ln[2]
    assert ln[8] is None or ("Price: " + ln[8]) in PROW, ln
PL_FIRST = 70
PL_LAST = PL_FIRST + len(LINES) - 1
rows = [(1, [(1, "SCE Procurement", "title")]),
        (2, [(1, "Physical basis of the fictional SCE AP Ledger (Session 2.8). Required quantities follow from the agreed activity data; prices and fixed spends are decided inputs. Each ledger line carries a procurement key; the table below reconciles the ledger to the requirement.", "note")])]
rows += table(4, hdr7, rows7(pin))
rows.append((68, [(1, "Procurement reconciliation", "bold"), (2, '=COUNTIF(M%d:M%d,"CHECK")' % (PL_FIRST, PL_LAST), "tot"), (3, "lines not reconciled (must be 0)", "note")]))
data = []
for k, ln in enumerate(LINES):
    rn = PL_FIRST + k
    price = "=" + pc("Price: " + ln[8]) if ln[8] else 1
    data.append([(ln[0], "text"), (ln[1], "text"), (ln[2], "text"), (ln[3], "c_g"), (ln[4], "text"), (ln[5], "text"), ("=" + ln[6], "c_n"), (price, "c_d"),
                 ("=G%d*H%d" % (rn, rn), "c_n"), ('=SUMIFS(%s!$G$6:$G$999,%s!$T$6:$T$999,A%d)' % ("'SCE AP Ledger'", "'SCE AP Ledger'", rn), "c_n"),
                 ('=SUMIFS(%s!$L$6:$L$999,%s!$T$6:$T$999,A%d)' % ("'SCE AP Ledger'", "'SCE AP Ledger'", rn), "c_n"),
                 ("=IF(I%d=0,0,K%d/I%d-1)" % (rn, rn, rn), "c_p"), ('=IF(ABS(L%d)<0.001,"OK","CHECK")' % rn, "text")])
rows += table(69, ["Key", "Description", "NAICS", "Scope 3 category", "Receiving entity", "Unit", "Required quantity", "Price USD per unit", "Required spend USD", "Ledger quantity", "Ledger USD", "Difference", "Check"], data)
sh_pr = (rows, [48, 40, 9, 10, 22, 10, 18, 14, 18, 18, 18, 11, 9])

# ---------- SCE Countries ----------
CD = sys.argv[5]
pg = list(_csv.DictReader(open(_ros.path.join(CD, "SCE_MSI_Data_CountryPopGrid_v2.csv"), encoding="utf-8")))
wr = list(_csv.DictReader(open(_ros.path.join(CD, "SCE_MSI_Data_CountryWaste_v1.csv"), encoding="utf-8")))
wd = {r["iso3"]: r for r in wr[1:]}
WCOLS = ["open_dump", "controlled_landfill", "sanitary_landfill", "unspecified_landfill", "anaerobic_digestion", "composting", "recycling", "incineration", "mbt", "rdf", "other", "uncollected", "unaccounted"]
C_FIRST = 31
C_LAST = C_FIRST + len(pg) - 1
CR = lambda col: "$%s$%d:$%s$%d" % (col, C_FIRST, col, C_LAST)
cin = [
 ("Share of gifts that use electricity", 0, "in_p", "", P, "", ""),
 ("Electricity use per powered gift", 0, "in_d", "", P, "", ""),
 ("Powered gift lifetime", 0, "in_n", "", P, "", ""),
 ("World average grid intensity (gap fill)", 458.29, "c_d", "g CO2e/kWh", A, "Published statistic", "Ember via Our World in Data, World (country_data_V1.md); used where a country has no value"),
 ("World waste mix, landfill and other (gap fill)", "=SUM(%s)/SUMPRODUCT(%s,%s)" % (CR("AF"), CR("C"), CR("Y")), "c_p", "fraction", C, "", "Population weighted over countries with World Bank data"),
 ("World waste mix, combustion (gap fill)", "=SUM(%s)/SUMPRODUCT(%s,%s)" % (CR("AG"), CR("C"), CR("Y")), "c_p", "fraction", C, "", ""),
 ("World waste mix, recycling (gap fill)", "=SUM(%s)/SUMPRODUCT(%s,%s)" % (CR("AH"), CR("C"), CR("Y")), "c_p", "fraction", C, "", ""),
 ("Gifts delivered", "=SUM(%s)" % CR("D"), "c_n", "gifts", C, "", "One gift per human, allocated by 2025 population"),
 ("Category 11, use of powered gifts", "=SUM(%s)" % CR("AC"), "tot", "t CO2e", C, "", "Lifetime use phase electricity of powered gifts delivered in 2025. Feeds SCE Scope 3 Supplement"),
 ("Category 12, end of life", "=SUM(%s)" % CR("AD"), "tot", "t CO2e", C, "", "Gifts, packaging and wrapping. Feeds SCE Scope 3 Supplement"),
 ("Check: gifts = SCE Activity Data B5", '=IF(ABS(B12-%s!B5)<1,"OK","CHECK")' % AD, "bold", "", C, "", ""),
]
cin = apply_register(cin, "SCE Countries")
for i, (p, v, s, u, st_, dq, nt) in enumerate(cin[:3]):
    pass
rows = [(1, [(1, "SCE Countries", "title")]),
        (2, [(1, "Scope 3 categories 11 and 12 by country (Session 2.9). Gifts follow population (UN WPP 2024). Category 11 uses Ember lifecycle grid intensity (conservative; combustion only factors are the target). Category 12 uses the World Bank What a Waste treatment mix with EPA WARM based factors from the EPA calculator.", "note")])]
rows += table(4, hdr7, rows7(cin))
MAT = [
 ("Plastics", "=%s!B9*%s!B5" % (AD, PR), 327, "Mixed Plastics"),
 ("Wood", "=%s!B9*%s!B6" % (AD, PR), 309, "Dimensional Lumber"),
 ("Textiles", "=%s!B9*%s!B7" % (AD, PR), 332, "Carpet (proxy for synthetic fibre)"),
 ("Paper (product)", "=%s!B9*%s!B8" % (AD, PR), 323, "Mixed Paper (general)"),
 ("Electronics and batteries", "=%s!B9*%s!B11" % (AD, PR), 339, "Mixed Electronics"),
 ("Metal", "=%s!B9*%s!B9" % (AD, PR), 326, "Mixed Metals"),
 ("Paint", "=%s!B9*%s!B10" % (AD, PR), 327, "Mixed Plastics (dried paint film)"),
 ("Packaging (paperboard)", "=%s!B10" % AD, 303, "Corrugated Containers"),
 ("Wrapping paper", "=%s!B11" % AD, 324, "Mixed Paper (primarily residential)"),
]
EFX = "'Emission Factors'"
data = []
for (m, kg, er, nm) in MAT:
    data.append([(m, "text"), (kg, "c_g"), (nm + " (EPA Emission Factors row %d)" % er, "text"),
                 ('=IF(ISNUMBER(%s!C%d),%s!C%d,%s!D%d)' % (EFX, er, EFX, er, EFX, er), "c_g"), ("=%s!D%d" % (EFX, er), "c_g"),
                 ('=IF(ISNUMBER(%s!E%d),%s!E%d,%s!D%d)' % (EFX, er, EFX, er, EFX, er), "c_g")])
rows += table(17, ["Material in each gift", "kg per gift", "EPA material", "Recycled (t CO2e/short ton)", "Landfilled", "Combusted"], data)
rows.append((27, [(1, "kg CO2e per gift, by pathway", "bold"), (4, "=SUMPRODUCT($B$18:$B$26,D18:D26)/0.90718474", "c_g"), (5, "=SUMPRODUCT($B$18:$B$26,E18:E26)/0.90718474", "c_g"), (6, "=SUMPRODUCT($B$18:$B$26,F18:F26)/0.90718474", "c_g")]))
rows.append((28, [(1, "Check: material mass = gift mass", "bold"), (2, '=IF(ABS(SUM(B18:B26)-%s!B35)<0.0001,"OK","CHECK")' % AD, "bold"), (3, "Pathways without an EPA factor (NA) use the landfilled factor. Composting and digestion shares use the landfilled factor.", "note")]))
hdrc = ["ISO3", "Country", "Population 2025", "Gifts", "Grid (Ember, g CO2e/kWh)", "Grid used", "Grid source"] + ["WB " + w for w in WCOLS] + ["Landfill and other", "Combustion", "Recycling", "Total reported", "Waste data", "Share landfill and other", "Share combustion", "Share recycling", "Category 11 t CO2e", "Category 12 t CO2e", "EPR (any)", "Weighted landfill", "Weighted combustion", "Weighted recycling", "Product (t)", "Packaging (t)", "Wrapping (t)", "Plastics in products (t)", "Electrical, excluding batteries (t)", "Batteries (t)", "EPR packaging", "EPR electrical (WEEE)", "EPR batteries"]
data = []
def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None
for k, r in enumerate(pg):
    rn = C_FIRST + k
    w = wd.get(r["iso3"], {})
    grid = _f(r["grid_gco2e_per_kwh"])
    if grid == 0:
        grid = None   # D-2.9-07: a lifecycle intensity of zero is not valid; treated as missing
    rec = [(r["iso3"], "text"), (r["country"], "text"), (int(float(r["population_2025"])), "in_n"), ("=C%d*%s!$B$5/SUM(%s)" % (rn, AD, CR("C")), "c_n"),
           (grid, "in_d"), ('=IF(E%d="",$B$8,E%d)' % (rn, rn), "c_d"), (("Ember lifecycle " + r["grid_year"]) if grid is not None else ("World average (source value 0 rejected)" if r["grid_gco2e_per_kwh"] in ("0", "0.0") else "World average (gap fill)"), "text")]
    rec += [(_f(w.get(c)), "in_g") for c in WCOLS]
    rec += [("=SUM(H{0}:M{0})+P{0}+SUM(R{0}:T{0})".format(rn), "c_g"), ("=O{0}+Q{0}".format(rn), "c_g"), ("=N%d" % rn, "c_g"), ("=U{0}+V{0}+W{0}".format(rn), "c_g"),
            ("=IF(X%d>0,1,0)" % rn, "c_g"), ("=IF(Y{0}=1,U{0}/X{0},$B$9)".format(rn), "c_p"), ("=IF(Y{0}=1,V{0}/X{0},$B$10)".format(rn), "c_p"), ("=IF(Y{0}=1,W{0}/X{0},$B$11)".format(rn), "c_p"),
            ("=D{0}*$B$5*$B$6*$B$7*F{0}/1000000".format(rn), "c_n"), ("=D{0}*(Z{0}*$E$27+AA{0}*$F$27+AB{0}*$D$27)/1000".format(rn), "c_n"), (w.get("epr_any") or "", "text"),
            ("=IF(Y{0}=1,C{0}*U{0}/X{0},0)".format(rn), "c_n"), ("=IF(Y{0}=1,C{0}*V{0}/X{0},0)".format(rn), "c_n"), ("=IF(Y{0}=1,C{0}*W{0}/X{0},0)".format(rn), "c_n"),
            ("=D{0}*%s!$B$9/1000".format(rn) % AD, "c_n"), ("=D{0}*%s!$B$10/1000".format(rn) % AD, "c_n"), ("=D{0}*%s!$B$11/1000".format(rn) % AD, "c_n"),
            ("=D{0}*%s!$B$9*%s!$B$5/1000".format(rn) % (AD, PR), "c_n"), ("=D{0}*%s!$B$9*%s!$B$11*(1-%s!$B$13)/1000".format(rn) % (AD, PR, PR), "c_n"),
            ("=D{0}*%s!$B$9*%s!$B$11*%s!$B$13/1000".format(rn) % (AD, PR, PR), "c_n"),
            (w.get("epr_packaging") or "", "text"), (w.get("epr_weee") or "", "text"), (w.get("epr_batteries") or "", "text")]
    data.append(rec)
rows += table(C_FIRST - 1, hdrc, data)
rows.append((C_LAST + 2, [(1, "Total", "bold")] + [(c, "=SUM(%s%d:%s%d)" % (col_letter(c), C_FIRST, col_letter(c), C_LAST), "tot") for c in (3, 4, 29, 30, 35, 36, 37, 38, 39, 40)]))
sh_cn = (rows, [8, 30, 15, 15, 12, 10, 22] + [9] * 13 + [11, 11, 11, 11, 8, 11, 11, 11, 15, 15, 8, 14, 14, 14, 14, 14, 14, 14, 14, 14, 10, 10, 10])

# ---------- SCE Franchises ----------
fr = [
 ("Licensed mall Santas", 0, "in_n", "", P, "", ""),
 ("Grotto lighting and display load", 0, "in_d", "", P, "", ""),
 ("Opening hours per day", 0, "in_n", "", P, "", ""),
 ("Season length", 0, "in_n", "", P, "", ""),
 ("Grotto floor area", 0, "in_n", "", P, "", ""),
 ("Mall energy intensity", 0, "in_n", "", P, "", ""),
 ("Electricity per grotto", "=B6*B7*B8+B9*B10*B8/365", "c_n", "kWh", C, "", "Grotto load plus a seasonal share of mall energy for the grotto floor area"),
 ("Grid intensity, United States", '=INDEX(%s!%s,MATCH("USA",%s!%s,0))' % (CN, CR("F"), CN, CR("A")), "c_d", "g CO2e/kWh", C, "", "SCE Countries (Ember lifecycle); licensees operate mostly in North American malls"),
 ("Emissions per grotto", "=B11*B12/1000000", "c_g", "t CO2e", C, "", ""),
 ("Category 14, franchises", "=B5*B13", "tot", "t CO2e", C, "", "Franchisees' Scope 1 and 2, average data method. Feeds SCE Scope 3 Supplement"),
]
fr = apply_register(fr, "SCE Franchises")
rows = [(1, [(1, "SCE Franchises", "title")]),
        (2, [(1, "Scope 3 category 14 (Session 2.9): mall Santas licensed by North_Pole_8 LLC. Average data method: energy per grotto x number of licensees.", "note")])]
rows += table(4, hdr7, rows7(fr))
sh_fr = (rows, [40, 18, 14, 13, 18, 80])

# ---------- SCE Entities ----------
ent = [
 ("Santa Claus Enterprises", "Holding company", 1.0, "", "Yes", "Yes", "Parent"),
 ("North_Pole_1 LLC", "Workshop and elf village", 1.0, "", "Yes", "Yes", ""),
 ("North_Pole_2 LLC", "Coal power station and geothermal", 0.6, "Mrs. Claus Family Trust (40%)", "Yes", "Yes", "Majority owned; equity share brings back Scope 2 for the 40% share"),
 ("North_Pole_3 LLC", "Underground coal mine", 0.49, "Krampus Holdings (51%)", "No", "Yes", "Minority owned but operated by Santa under an operating agreement"),
 ("North_Pole_4 LLC", "Data center (Naughty or Nice list)", 0.5, "Tooth Fairy Ventures (50%)", "Joint", "Yes", "Joint venture; Santa staffs and powers it, so holds operational control (proposed)"),
 ("North_Pole_5 LLC", "Polar Procurement (purchasing company)", 1.0, "", "Yes", "Yes", "Issues all supplier purchase orders; ships to the Arctic drop off point"),
 ("North_Pole_6 LLC", "Fleet: icebreakers, cargo aircraft (leased), sleigh", 1.0, "", "Yes", "Yes", "Aircraft leased from an external lessor; operated by Santa"),
 ("North_Pole_7 LLC", "Reindeer ranch", 1.0, "", "Yes", "Yes", ""),
 ("North_Pole_8 LLC", "Brand licensing to mall Santas", 1.0, "", "Yes", "Yes", "Licensees are franchises: Scope 3 category 14"),
]
rows = [(1, [(1, "SCE Entities", "title")]),
        (2, [(1, "Group structure and inclusion under the three GHG Protocol consolidation approaches. Partners are fictional or folklore. Selected approach in B4.", "note")]),
        (4, [(1, "Selected consolidation approach", "bold"), (2, "Operational control", "in_g"), (3, "Options: Equity share, Financial control, Operational control", "note")])]
hdr = ["Entity", "Function", "Santa ownership", "Partner", "Financial control (Santa)", "Operational control (Santa)", "Inclusion: equity share", "Inclusion: financial control", "Inclusion: operational control", "Inclusion: selected approach", "Note"]
rows.append((6, [(i + 1, h, "hdr") for i, h in enumerate(hdr)]))
for k, e in enumerate(ent):
    rn = 7 + k
    rows.append((rn, [(1, e[0], "text"), (2, e[1], "text"), (3, e[2], "in_p"), (4, e[3], "text"), (5, e[4], "in_g"), (6, e[5], "in_g"),
                      (7, "=C%d" % rn, "c_p"), (8, '=IF(E%d="Yes",1,IF(E%d="Joint",C%d,0))' % (rn, rn, rn), "c_p"),
                      (9, '=IF(F%d="Yes",1,IF(F%d="Joint",C%d,0))' % (rn, rn, rn), "c_p"),
                      (10, '=IF($B$4="Equity share",G%d,IF($B$4="Financial control",H%d,I%d))' % (rn, rn, rn), "c_p"), (11, e[6], "text")]))
sh_en = (rows, [26, 42, 12, 30, 14, 14, 14, 14, 14, 14, 60])

# ---------- SCE AP Ledger (fictional) ----------
quarter_dates = ["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-15"]
half_dates = ["2025-05-15", "2025-11-15"]
L_FIRST = 6
lrows = []
n = 0
for (key, desc, naics, cat, recv, unit, xq, q, pname, sups, ninv) in LINES:
    price = pv("Price: " + pname) if pname else 1.0
    dates = quarter_dates if ninv == 4 else (half_dates if ninv == 2 else ["2025-10-01"])
    per = q / len(sups) / ninv
    for (sname, ctry) in sups:
        for dt in dates:
            n += 1
            qty = None if unit == "USD" else (round(per) if unit in ("uniforms", "servers") else round(per, 1))
            amt = round(per, 2) if unit == "USD" else round(qty * price, 2)
            lrows.append(("NP5-2025-%04d" % n, dt, recv, sname, ctry, desc, qty, "" if unit == "USD" else unit, amt, "USD", 1.0, naics, cat, key))
L_LAST = L_FIRST + len(lrows) - 1
LG = "'SCE AP Ledger'"
rows = [(1, [(1, "SCE AP Ledger", "title")]),
        (2, [(1, "FICTIONAL accounts payable ledger of North_Pole_5 LLC (Polar Procurement) for 2025, invoiced in USD. Suppliers and invoices are invented; quantities follow the agreed activity data and reconcile to SCE Procurement (key in column T). Spend based method: USD x deflator x EPA factor with margins.", "note")]),
        (3, [(1, "Deflator (2025 USD to 2022 USD)", "bold"), (2, "=%s!B6" % EFS, "c_g")])]
hdr = ["Invoice ID", "Date", "Receiving entity", "Supplier (fictional)", "Country", "Description", "Quantity", "Unit", "Amount (invoice currency)", "Currency", "FX to USD", "Amount USD 2025", "NAICS", "Scope 3 category", "Method", "Factor kg CO2e/2022 USD", "t CO2e", "Status", "Data quality", "Procurement key"]
rows.append((L_FIRST - 1, [(i + 1, h, "hdr") for i, h in enumerate(hdr)]))
for k, r in enumerate(lrows):
    rn = L_FIRST + k
    rows.append((rn, [(1, r[0], "text"), (2, r[1], "text"), (3, r[2], "text"), (4, r[3], "text"), (5, r[4], "text"), (6, r[5], "text"),
                      (7, r[6], "in_n"), (8, r[7], "text"), (9, r[8], "in_n"), (10, r[9], "text"), (11, r[10], "in_d"),
                      (12, "=I%d*K%d" % (rn, rn), "c_n"), (13, r[11], "in_g"), (14, r[12], "in_g"), (15, "Spend based", "text"),
                      (16, "=INDEX(%s!$G$%d:$G$%d,MATCH(M%d,%s!$A$%d:$A$%d,0))" % (EFS, EF_FIRST, EF_LAST, rn, EFS, EF_FIRST, EF_LAST), "c_g"),
                      (17, "=L%d*$B$3*P%d/1000" % (rn, rn), "c_n"), (18, D_, "text"), (19, "Spend based (EEIO), fictional invoice", "text"), (20, r[13], "text")]))
TOT = L_LAST + 2
rows.append((TOT, [(1, "Total", "bold"), (12, "=SUM(L%d:L%d)" % (L_FIRST, L_LAST), "tot"), (17, "=SUM(Q%d:Q%d)" % (L_FIRST, L_LAST), "tot")]))
sh_lg = (rows, [15, 11, 20, 30, 12, 44, 14, 9, 18, 8, 8, 18, 9, 9, 12, 12, 14, 12, 30, 10])
assert L_LAST < 999
LQ = "%s!$Q$%d:$Q$%d" % (LG, L_FIRST, L_LAST)
LN = "%s!$N$%d:$N$%d" % (LG, L_FIRST, L_LAST)
LL = "%s!$L$%d:$L$%d" % (LG, L_FIRST, L_LAST)
LR = "%s!$R$%d:$R$%d" % (LG, L_FIRST, L_LAST)

# ---------- SCE Scope 3 Supplement ----------
def led(cat, name):
    return ("Category %d" % cat, name, "=SUMIFS(%s,%s,%d)" % (LL, LN, cat), "c_n", "USD 2025", "ledger", "text", "", "=SUMIFS(%s,%s,%d)" % (LQ, LN, cat), "Reported", D_, "Spend based (EEIO), fictional receipts", "SCE AP Ledger, category %d" % cat)
s3 = [
 led(1, "Purchased goods and services"),
 led(2, "Capital goods"),
 led(3, "Fuel and energy related activities (purchased fuels, upstream)"),
 led(4, "Upstream transportation (suppliers to Arctic drop off port)"),
 led(5, "Waste generated in operations (scrap and elf village waste)"),
 led(6, "Business travel (elf supplier visits)"),
 ("Category 12", "End of life of gifts, packaging and wrapping (by country)", "=%s!B12" % CN, "c_n", "gifts", "=I11/C11*1000", "c_g", "kg CO2e/gift", "=%s!B14" % CN, "Reported", D_, "Average data (country waste mix, EPA WARM based factors)", "SCE Countries; Session 2.9; reported as producer of the gifts"),
 ("Category 14", "Franchises: licensed mall Santas (North_Pole_8 LLC)", "=%s!B5" % FR, "c_n", "licensees", "=%s!B13" % FR, "c_g", "t CO2e/licensee", "=%s!B14" % FR, "Reported", D_, "Average data (energy per grotto)", "SCE Franchises; Session 2.9"),
 ("Category 11", "Use of gifts that use power (by country)", "=%s!B12*%s!B5" % (CN, CN), "c_n", "powered gifts", "=I13/C13*1000", "c_g", "kg CO2e/powered gift", "=%s!B13" % CN, "Reported", D_, "Average data (lifetime electricity x country grid)", "SCE Countries; Session 2.9; direct use phase emissions"),
]
hdr = ["Scope 3 category", "Source", "Activity", "Unit", "", "Factor", "Factor unit", "", "t CO2e", "Reporting", "Status", "Data quality", "Note"]
data = []
for r in s3:
    data.append([(r[0], "text"), (r[1], "text"), (r[2], r[3]), (r[4], "text"), (None, "text"), (r[5], r[6]), (r[7], "text"), (None, "text"), (r[8], "c_n"), (r[9], "text"), (r[10], "text"), (r[11], "text"), (r[12], "text")])
rows = [(1, [(1, "SCE Scope 3 Supplement", "title")]),
        (2, [(1, "Scope 3 categories outside the EPA calculator. Categories 1 to 6 come from the fictional SCE AP Ledger (spend based); 11 and 12 from SCE Countries; 14 from SCE Franchises. Only gifts manufactured by Santa are in scope.", "note")])]
rows += table(4, hdr, data)
rows += [(16, [(1, "Total reported", "bold"), (9, "=SUMIFS(I5:I14,J5:J14,\"Reported\")", "tot")]),
         (17, [(1, "Total disclosed only", "bold"), (9, "=SUMIFS(I5:I14,J5:J14,\"Disclosed only\")", "tot")])]
sh_s3 = (rows, [14, 52, 18, 14, 2, 12, 20, 2, 16, 15, 13, 36, 50])

# ---------- SCE Consolidated Summary ----------
STAT = ["'SCE Activity Data'!D5:D46", "'SCE Coal Mine Methane'!D5:D14", "'SCE Reindeer'!D5:D18", "'SCE Fleet'!D5:D29", "'SCE Fire and SF6'!D5:D31", "'SCE Procurement'!D5:D66", "'SCE Countries'!D5:D15", "'SCE Franchises'!D5:D14"]
PH = "+".join('COUNTIF(%s,"Placeholder")' % s for s in STAT) + "+COUNTIFS('SCE Scope 3 Supplement'!K5:K14,\"Placeholder\",'SCE Scope 3 Supplement'!J5:J14,\"Reported\")"
DG = "+".join('COUNTIF(%s,"Delegated")' % s for s in STAT)
CHK = ("COUNTIF('SCE Fire and SF6'!B31,\"CHECK\")+COUNTIF('SCE Procurement'!B12,\"CHECK\")+COUNTIF('SCE Countries'!B15,\"CHECK\")+COUNTIF('SCE Countries'!B28,\"CHECK\")"
       "+COUNTIF('SCE Reindeer'!B31,\"MISMATCH\")")
EN = "'SCE Entities'"
cs = [
 ("Scope 1", "EPA calculator, Scope 1 gross", "=Summary!G40", "c_n", "EPA Summary G40: stationary (coal, wood), mobile, fire suppression"),
 ("Scope 1", "Coal mine methane", "='SCE Coal Mine Methane'!B14", "c_n", "SCE Coal Mine Methane B14"),
 ("Scope 1", "Reindeer", "='SCE Reindeer'!B18", "c_n", "SCE Reindeer B18 (eight named reindeer)"),
 ("Scope 1", "SF6 from electrical switchgear", "=%s!B29" % FS, "c_n", "SCE Fire and SF6 B29"),
 ("Scope 1", "Total Scope 1", "=SUM(C5:C8)", "tot", "Operational control (SCE Entities B4)"),
 ("Scope 2", "Location based (EPA)", "=Summary!G50", "c_n", "EPA Summary G50. Zero: no purchased energy under operational control"),
 ("Scope 2", "Market based (EPA)", "=Summary!G59", "c_n", "EPA Summary G59. Zero"),
 ("Scope 3", "EPA calculator categories (travel, commuting, upstream transport, waste)", "=SUM(Summary!G72:G75)", "c_n", "Zero by design; Scope 3 is calculated in the SCE sheets"),
 ("Scope 3", "SCE supplement, reported", "='SCE Scope 3 Supplement'!I16", "c_n", "Categories 1 to 6, 11, 12, 14"),
 ("Scope 3", "Total Scope 3", "=C12+C13", "tot", ""),
 ("Total", "Gross total (Scope 1 + Scope 2 location based + Scope 3)", "=C9+C10+C14", "tot", "Gross. Offsets are never netted"),
 ("Memo", "Biogenic CO2 (wood fireplaces)", "=Summary!G80+Summary!G81", "c_n", "Reported separately, outside the scopes"),
 ("Memo", "Disclosed only (outside the total)", "='SCE Scope 3 Supplement'!I17", "c_n", "None in 2025"),
 ("Memo", "Purchased offsets", "=Offsets!D27+Offsets!D28+SUM(Offsets!D30:D33)", "c_n", "Shown for transparency only; not deducted"),
 ("Check", "Placeholders remaining in reported input rows", "=" + PH, "tot", "Must be 0 before publication"),
 ("Check", "Ledger lines still placeholder", "=COUNTIF(%s,\"Placeholder\")" % LR, "tot", "Must be 0 before publication"),
 ("Check", "Procurement lines not reconciled to the ledger", "=%s!B68" % PR, "tot", "Must be 0 before publication"),
 ("Check", "Failed internal checks (fire, material mix, gifts, gift mass, herd)", "=" + CHK, "tot", "Must be 0 before publication"),
 ("Memo", "Inputs decided by Claude under delegation (for Robin's review)", "=" + DG, "c_n", "Status Delegated; see registers/SCE_MSI_Register_DecisionLog_v1.csv"),
 ("Check", "Inventory status", "=IF(C19+C20+C21+C22+C57>0,\"NOT FINAL: placeholders or failed checks\",\"Complete: no placeholders, all checks pass\")", "bold", "Publication gate"),
]
rows = [(1, [(1, "SCE Consolidated Summary", "title")]),
        (2, [(1, "Santa Claus Enterprises group, calendar year 2025 (base year), operational control. Metric tons CO2e, gross, AR5 GWPs.", "note")])]
rows += table(4, ["Scope", "Line", "t CO2e", "Source cell or note"], [[(r[0], "text"), (r[1], "text"), (r[2], r[3]), (r[4], "text")] for r in cs])
eq = [
 ("Entity", "North_Pole_2 Scope 1 (power station, CO2 fire system, SF6)", "=%s!B31*%s!B33/1000+%s!B22+%s!B27" % (AD, AD, FS, FS), "c_n", "t CO2e"),
 ("Entity", "North_Pole_3 Scope 1 (mine methane, mining diesel, CO2 fire system)", "='SCE Coal Mine Methane'!B14+%s!B28*'Emission Factors'!B48/1000+%s!B21" % (FL, FS), "c_n", "t CO2e. Mining diesel: CO2 only (CH4 and N2O under 1%)"),
 ("Entity", "North_Pole_4 Scope 1 (HFC-227ea, SF6)", "=%s!B20+%s!B28" % (FS, FS), "c_n", "t CO2e"),
 ("Entity", "Workshop electricity (North_Pole_1)", "=%s!B5*%s!B9*%s!B12/1000" % (AD, AD, AD), "c_n", "MWh from North_Pole_2"),
 ("Entity", "Data center electricity (North_Pole_4)", "=%s!B5*%s!B13*%s!B14*%s!B19/1000" % (AD, AD, AD, AD), "c_n", "MWh from North_Pole_2"),
 ("Scope 1", "Scope 1, equity share", "=C9-(1-%s!C9)*C28-(1-%s!C10)*C29-(1-%s!C11)*C30" % (EN, EN, EN), "tot", "Operational control total less partners' shares of North_Pole_2 (40%), North_Pole_3 (51%), North_Pole_4 (50%)"),
 ("Scope 2", "Scope 2, equity share", "=%s!B34*(1-%s!C9)*(C31*%s!C8+C32*%s!C11)" % (AD, EN, EN, EN), "tot", "Electricity bought from North_Pole_2 for the 40% of the plant outside the group, at the plant average rate"),
 ("Scope 3", "Scope 3, equity share", "=C14", "tot", "Kept equal to operational control (simplification)"),
 ("Total", "Gross total, equity share", "=C33+C34+C35", "tot", ""),
 ("Total", "Difference, equity share minus operational control", "=C36-C15", "c_n", ""),
]
rows.append((26, [(1, "Equity share comparison (GHG Protocol Corporate Standard, Chapter 3)", "bold")]))
rows += table(27, ["Scope", "Line", "Value", "Unit or note"], [[(r[0], "text"), (r[1], "text"), (r[2], r[3]), (r[4], "text")] for r in eq])
sh_cs = (rows, [12, 66, 30, 70])

# ---------- SCE Gas Breakdown (v14) ----------
GB = "'SCE Gas Breakdown'"
STC, MOB, EFS2 = "'Stationary Combustion'", "'Mobile Sources'", "'Emission Factors'"
SPS = "%s!$B$31/(%s!$B$31+%s!$B$32)" % (AD, AD, AD)
SBL = "%s!$B$32/(%s!$B$31+%s!$B$32)" % (AD, AD, AD)
gas_rows = [
 ("Coal, power station", NP[2], "=%s!C104/1000*%s" % (STC, SPS), "=%s!D104/1000000*%s" % (STC, SPS), "=%s!E104/1000000*%s" % (STC, SPS), 0, 0, "EPA Stationary Combustion row 104, split by mmBtu"),
 ("Coal, heating boilers", NP[1], "=%s!C104/1000*%s" % (STC, SBL), "=%s!D104/1000000*%s" % (STC, SBL), "=%s!E104/1000000*%s" % (STC, SBL), 0, 0, "EPA Stationary Combustion row 104, split by mmBtu"),
 ("Wood fireplaces", NP[1], 0, "=%s!D131/1000000" % STC, "=%s!E131/1000000" % STC, 0, 0, "EPA Stationary Combustion row 131; CO2 is biogenic (memo)"),
 ("Icebreakers (marine gas oil)", NP[6], "=%s!B25*%s!B48/1000" % (FL, EFS2), "=%s!D275/1000000" % MOB, "=%s!E275/1000000" % MOB, 0, 0, "EPA Mobile Sources row 275"),
 ("Leased cargo aircraft (jet fuel)", NP[6], "=%s!B26*%s!B50/1000" % (FL, EFS2), "=%s!D277/1000000" % MOB, "=%s!E277/1000000" % MOB, 0, 0, "EPA Mobile Sources row 277"),
 ("Mining equipment (diesel)", NP[3], "=%s!B28*%s!B48/1000" % (FL, EFS2), "=%s!D288/1000000" % MOB, "=%s!E288/1000000" % MOB, 0, 0, "EPA Mobile Sources row 288"),
 ("Snowplows and snowmobiles (diesel)", NP[1], "=%s!B29*%s!B48/1000" % (FL, EFS2), "=%s!D300/1000000" % MOB, "=%s!E300/1000000" % MOB, 0, 0, "EPA Mobile Sources row 300"),
 ("Coal mine methane", NP[3], 0, "='SCE Coal Mine Methane'!B12", 0, 0, 0, "SCE Coal Mine Methane B12"),
 ("Fire suppression, data halls (HFC-227ea)", NP[4], 0, 0, 0, "=%s!B13/1000" % FS, 0, "SCE Fire and SF6 B13"),
 ("Fire suppression, mine (CO2)", NP[3], "=%s!B15*%s!B12/1000" % (FS, FS), 0, 0, 0, 0, "SCE Fire and SF6 B15 x B12"),
 ("Fire suppression, power station (CO2)", NP[2], "=%s!B16*%s!B12/1000" % (FS, FS), 0, 0, 0, 0, "SCE Fire and SF6 B16 x B12"),
 ("SF6, power station switchgear", NP[2], 0, 0, 0, 0, "=%s!B23*%s!B25/1000" % (FS, FS), "SCE Fire and SF6"),
 ("SF6, data center substation", NP[4], 0, 0, 0, 0, "=%s!B24*%s!B25/1000" % (FS, FS), "SCE Fire and SF6"),
 ("Reindeer", NP[7], 0, "=('SCE Reindeer'!B13+'SCE Reindeer'!B14)*'SCE Reindeer'!B5", "='SCE Reindeer'!B16*'SCE Reindeer'!B5", 0, 0, "SCE Reindeer"),
]
G_FIRST = 6
G_LAST = G_FIRST + len(gas_rows) - 1
data = []
for k, (src, ent_, co2, ch4, n2o, hfc, sf6, note) in enumerate(gas_rows):
    rn = G_FIRST + k
    data.append([(src, "text"), (ent_, "text"), (co2, "c_n"), (ch4, "c_g"), (n2o, "c_g"), (hfc, "c_g"), (sf6, "c_g"),
                 ("=C{0}+D{0}*CH4_GWP+E{0}*N2O_GWP+F{0}*{1}!C385+G{0}*{1}!C393".format(rn, EFS2), "c_n"), (note, "text")])
rows = [(1, [(1, "SCE Gas Breakdown", "title")]),
        (2, [(1, "Scope 1 by greenhouse gas and by source, as required by the GHG Protocol Corporate Standard (chapter 9). Metric tons of each gas; CO2e with IPCC AR5 GWPs. PFCs and NF3: none in the group.", "note")])]
rows += table(G_FIRST - 1, ["Source", "Entity", "CO2 (t)", "CH4 (t)", "N2O (t)", "HFC-227ea (t)", "SF6 (t)", "t CO2e", "Source cells"], data)
GT = G_LAST + 2
rows.append((GT, [(1, "Total, metric tons of gas", "bold")] + [(c, "=SUM(%s%d:%s%d)" % (col_letter(c), G_FIRST, col_letter(c), G_LAST), "tot") for c in range(3, 9)]))
rows.append((GT + 1, [(1, "Total in t CO2e by gas", "bold"), (3, "=C%d" % GT, "c_n"), (4, "=D%d*CH4_GWP" % GT, "c_n"), (5, "=E%d*N2O_GWP" % GT, "c_n"), (6, "=F%d*%s!C385" % (GT, EFS2), "c_n"), (7, "=G%d*%s!C393" % (GT, EFS2), "c_n"), (8, "=SUM(C%d:G%d)" % (GT + 1, GT + 1), "tot")]))
rows.append((GT + 2, [(1, "GWP used (AR5)", "bold"), (3, 1, "c_g"), (4, "=CH4_GWP", "c_g"), (5, "=N2O_GWP", "c_g"), (6, "=%s!C385" % EFS2, "c_g"), (7, "=%s!C393" % EFS2, "c_g")]))
rows.append((GT + 3, [(1, "PFCs and NF3", "bold"), (3, "None: no aluminum smelting, semiconductor manufacturing or other source in the group", "note")]))
rows.append((GT + 4, [(1, "Memo: biogenic CO2 (wood)", "bold"), (3, "=%s!C137/1000" % STC, "c_n")]))
rows.append((GT + 5, [(1, "Check: total = Scope 1", "bold"), (2, '=IF(ABS(H%d-\'SCE Consolidated Summary\'!C9)<1,"OK","CHECK")' % GT, "bold")]))
GCHK = GT + 5
sh_gb = (rows, [40, 20, 15, 13, 12, 13, 11, 15, 50])

# ---------- SCE Entity View (v14) ----------
LGE = "%s!$C$%d:$C$%d" % (LG, L_FIRST, L_LAST)
S3S = "'SCE Scope 3 Supplement'"
ev = []
for k, nm in enumerate(NP):
    rn = 6 + k
    er = 7 + k
    s3x = "=%s!I11+%s!I13+%s!I14" % (S3S, S3S, S3S) if k == 1 else ("=%s!I12" % S3S if k == 8 else 0)
    elec = "=%s!B5*%s!B9*%s!B12/1000" % (AD, AD, AD) if k == 1 else ("=%s!B5*%s!B13*%s!B14*%s!B19/1000" % (AD, AD, AD, AD) if k == 4 else 0)
    ev.append([(nm, "text"), ("='SCE Entities'!B%d" % er, "text"), ("='SCE Entities'!C%d" % er, "c_p"),
               ("=SUMIF(%s!$B$%d:$B$%d,A%d,%s!$H$%d:$H$%d)" % (GB, G_FIRST, G_LAST, rn, GB, G_FIRST, G_LAST), "c_n"),
               ("=SUMIF(%s,A%d,%s)" % (LGE, rn, LQ), "c_n"), (s3x, "c_n"), ("=D%d+E%d+F%d" % (rn, rn, rn), "tot"),
               (elec, "c_n"), ("=H%d*%s!$B$34" % (rn, AD), "c_n"),
               ("='SCE Entities'!I%d" % er, "c_p"), ("='SCE Entities'!G%d" % er, "c_p"), ("='SCE Entities'!H%d" % er, "c_p")])
rows = [(1, [(1, "SCE Entity View", "title")]),
        (2, [(1, "Inventory by legal entity under operational control. Scope 3 categories 1 to 6 follow the receiving entity on each invoice; categories 11 and 12 belong to North_Pole_1 (producer of the gifts), category 14 to North_Pole_8 (licensor). Electricity from North_Pole_2 is internal (not Scope 2 under operational control).", "note")])]
rows += table(5, ["Entity", "Function", "Santa ownership", "Scope 1", "Scope 3, categories 1 to 6", "Scope 3, categories 11, 12, 14", "Total", "Electricity from North_Pole_2 (MWh)", "Embedded at plant rate (t, internal)", "Inclusion: operational control", "Inclusion: equity share", "Inclusion: financial control"], ev)
E_LAST = 6 + len(NP) - 1
rows.append((E_LAST + 1, [(1, "Total", "bold")] + [(c, "=SUM(%s6:%s%d)" % (col_letter(c), col_letter(c), E_LAST), "tot") for c in (4, 5, 6, 7, 8, 9)]))
rows.append((E_LAST + 2, [(1, "Check: entity totals = Scope 1 and Scope 3", "bold"), (2, '=IF(AND(ABS(D%d-\'SCE Consolidated Summary\'!C9)<1,ABS(E%d+F%d-\'SCE Consolidated Summary\'!C14)<1),"OK","CHECK")' % (E_LAST + 1, E_LAST + 1, E_LAST + 1), "bold")]))
ECHK = E_LAST + 2
sh_ev = (rows, [26, 40, 11, 15, 16, 16, 15, 16, 16, 13, 13, 13])

# ---------- SCE Uncertainty (v14) ----------
REG_U = _read("SCE_MSI_Register_Uncertainty_v1.csv")
U_FIRST = 6
data = []
for k, r in enumerate(REG_U):
    rn = U_FIRST + k
    data.append([(r["id"], "text"), (r["line"], "text"), (r["link"], "c_n"), (float(r["lower_pct"]) / 100, "in_p"), (float(r["upper_pct"]) / 100, "in_p"),
                 ("=C%d*D%d" % (rn, rn), "c_n"), ("=C%d*E%d" % (rn, rn), "c_n"), (r["data_quality"], "text"), (r["driver"], "text"), (r["improvement"], "text")])
U_LAST = U_FIRST + len(REG_U) - 1
rows = [(1, [(1, "SCE Uncertainty", "title")]),
        (2, [(1, "Indicative uncertainty by line (expert judgment, about a 95% interval) from registers/SCE_MSI_Register_Uncertainty_v1.csv, combined by error propagation assuming independent lines (IPCC Approach 1). Not a statistical result.", "note")])]
rows += table(U_FIRST - 1, ["ID", "Line", "t CO2e", "Lower (%)", "Upper (%)", "Lower (t)", "Upper (t)", "Data quality", "Main driver", "Improvement"], data)
UC = U_LAST + 2
S1R = "%d:%%s%d" % (U_FIRST, U_FIRST + 6)
rows.append((UC, [(1, "Scope 1 combined", "bold"), (3, "=SUM(C%d:C%d)" % (U_FIRST, U_FIRST + 6), "c_n"), (4, "=SQRT(SUMSQ(F%d:F%d))/C%d" % (U_FIRST, U_FIRST + 6, UC), "c_p"), (5, "=SQRT(SUMSQ(G%d:G%d))/C%d" % (U_FIRST, U_FIRST + 6, UC), "c_p")]))
rows.append((UC + 1, [(1, "Scope 3 combined", "bold"), (3, "=SUM(C%d:C%d)" % (U_FIRST + 7, U_LAST), "c_n"), (4, "=SQRT(SUMSQ(F%d:F%d))/C%d" % (U_FIRST + 7, U_LAST, UC + 1), "c_p"), (5, "=SQRT(SUMSQ(G%d:G%d))/C%d" % (U_FIRST + 7, U_LAST, UC + 1), "c_p")]))
rows.append((UC + 2, [(1, "Gross total combined", "bold"), (3, "=SUM(C%d:C%d)" % (U_FIRST, U_LAST), "tot"), (4, "=SQRT(SUMSQ(F%d:F%d))/C%d" % (U_FIRST, U_LAST, UC + 2), "c_p"), (5, "=SQRT(SUMSQ(G%d:G%d))/C%d" % (U_FIRST, U_LAST, UC + 2), "c_p")]))
rows.append((UC + 3, [(1, "Check: lines = gross total", "bold"), (2, '=IF(ABS(C%d-\'SCE Consolidated Summary\'!C15)<1,"OK","CHECK")' % (UC + 2), "bold")]))
UCHK = UC + 3
sh_un = (rows, [6, 40, 15, 10, 10, 14, 14, 34, 50, 44])

# ---------- Consolidated Summary additions (v14): financial control and intensity ----------
EVW = "'SCE Entity View'"
GBW = "'SCE Gas Breakdown'"
fc = [
 ("Scope 1", "Scope 1, financial control", "=SUMPRODUCT(%s!D6:D%d,%s!L6:L%d)" % (EVW, E_LAST, EVW, E_LAST), "tot", "Entity Scope 1 x financial control inclusion: North_Pole_3 (no financial control) out, North_Pole_4 (joint) at 50%"),
 ("Scope 2", "Scope 2, financial control", 0, "c_n", "Zero: the power station is fully consolidated; the mine buys no electricity"),
 ("Scope 3", "Scope 3, financial control", "=C14+%s!D9" % EVW, "tot", "Operational Scope 3 plus the mine's Scope 1 as category 3 (upstream of coal bought from North_Pole_3)"),
 ("Total", "Gross total, financial control", "=C40+C41+C42", "tot", ""),
 ("Total", "Difference, financial control minus operational control", "=C43-C15", "c_n", "Only the partner's half of the data center leaves the inventory; the mine moves from Scope 1 to Scope 3"),
]
cs_rows = sh_cs[0]
cs_rows.append((38, [(1, "Financial control comparison (GHG Protocol Corporate Standard, Chapter 3)", "bold")]))
cs_rows += table(39, ["Scope", "Line", "Value", "Unit or note"], [[(r[0], "text"), (r[1], "text"), (r[2], r[3]), (r[4], "text")] for r in fc])
inten = [
 ("Intensity", "Gross emissions per gift", "=C15/%s!B5*1000" % AD, "c_g", "kg CO2e per gift"),
 ("Intensity", "Scope 1 per gift", "=C9/%s!B5*1000" % AD, "c_g", "kg CO2e per gift"),
 ("Intensity", "Gross emissions per elf", "=C15/%s!B8" % AD, "c_g", "t CO2e per elf"),
 ("Intensity", "Power station rate (coal and geothermal mix)", "=%s!B34" % AD, "c_g", "t CO2e per MWh delivered"),
 ("Intensity", "Naughty or Nice check per person", "=%s!B13*%s!B19*%s!B34*1000" % (AD, AD, AD), "c_g", "g CO2e per person per check"),
 ("Intensity", "Fleet emissions per tonne of freight to the Pole", "=Summary!G33/%s!B12*1000" % FL, "c_g", "kg CO2e per tonne"),
 ("Intensity", "Fleet emissions per tonne km", "=Summary!G33*1000000/(%s!B15*%s!B16+%s!B14*%s!B17)" % (FL, FL, FL, FL), "c_g", "g CO2e per tonne km"),
 ("Intensity", "Categories 1 to 6 per USD spent", "=SUM('SCE Scope 3 Supplement'!I5:I10)/SUM('SCE Scope 3 Supplement'!C5:C10)*1000", "c_g", "kg CO2e per USD 2025"),
]
cs_rows.append((46, [(1, "Intensity metrics", "bold")]))
cs_rows += table(47, ["Type", "Metric", "Value", "Unit"], [[(r[0], "text"), (r[1], "text"), (r[2], r[3]), (r[4], "text")] for r in inten])
cs_rows.append((57, [(1, "Check", "bold"), (2, "v14 checks (gas breakdown, entity view, uncertainty)", "text"), (3, '=COUNTIF(%s!B%d,"CHECK")+COUNTIF(%s!B%d,"CHECK")+COUNTIF(\'SCE Uncertainty\'!B%d,"CHECK")+SUMPRODUCT(--ISERROR(\'SCE Uncertainty\'!C%d:G%d))' % (GBW, GCHK, EVW, ECHK, UCHK, U_FIRST, UCHK - 1), "tot"), (4, "Must be 0", "text")]))

# ---------- SCE Mod Log ----------
log_hdr = ["Mod ID", "Date", "Type", "Sheet or part", "What was added or changed", "Why (EPA calculator gap)", "Method and source", "Inputs", "Outputs feed into", "GHG Protocol note", "Status"]
log = [
 ["M00", DATE, "File", "Whole workbook", "Copy of EPA calculator_tool.xlsm (September 2024). Every version (SCE_MSI_Calculator_EPAExtended_vN.xlsm) is rebuilt from the EPA original by the build script; current version in planning_v3.md. Original EPA file kept unchanged", "Keep the EPA original as the reference", "Package level XML edit (scripts/build_epa_extended_v14.py); EPA macros, ActiveX controls and validation lists untouched", "", "", "", "Done"],
 ["M01", DATE, "Workbook setting", "workbook.xml calcPr", "Set fullCalcOnLoad so Excel recalculates all formulas when the file opens", "New SCE sheets are written without cached values", "Workbook calculation property", "", "All sheets", "", "Done"],
 ["M02", DATE, "New sheet", "SCE Mod Log", "This log", "Document every change to the EPA tool", "", "", "", "", "Done"],
 ["M03", DATE, "New sheet", "SCE Activity Data", "Activity drivers: gifts, elves, electricity, data center, heat, efficiencies, geothermal share, coal energy and tonnage", "EPA tool takes final fuel quantities only; Santa's coal is derived from energy demand", "Bottom up energy model; links EPA Heat Content D15", "Orange cells", "EPA Stationary Combustion F16 and F17 (linked to B31 and B32), SCE Coal Mine Methane, SCE Scope 3 Supplement", "Supports completeness and transparency", "Done; placeholders flagged"],
 ["M04", DATE, "New sheet", "SCE Coal Mine Methane", "Fugitive CH4 from underground coal mining and post mining", "No fugitive mining emissions sheet in the EPA tool", "IPCC 2006 Volume 2 Chapter 4, Tier 1 underground; GWP from EPA named range CH4_GWP", "Coal mined (Activity Data B30)", "SCE Consolidated Summary C6", "Scope 1 fugitive; owned mine", "Done"],
 ["M05", DATE, "New sheet", "SCE Reindeer", "Enteric fermentation and manure CH4 from owned reindeer", "No livestock sheet in the EPA tool", "IPCC 2006 Volume 4 Chapter 10, Tier 1 (deer as proxy); GWP from CH4_GWP", "Herd size, emission factors", "SCE Consolidated Summary C7", "Scope 1 (owned livestock)", "Done; manure factor to source"],
 ["M06", DATE, "New sheet", "SCE Scope 3 Supplement", "Scope 3 categories 1, 2, 12 (reported) and 11 (disclosed only)", "EPA tool covers only business travel, commuting, upstream transport and waste", "Placeholders; default method is spend based with EPA Supply Chain GHG Emission Factors v1.3 and CPI-U deflator 0.8795", "Gifts, wrapping", "SCE Consolidated Summary C12 and C16", "Gifts not sold: category 11 disclosed, not reported", "Done; spend based method in Session 2.8"],
 ["M07", DATE, "New sheet", "SCE Consolidated Summary", "Full inventory total: EPA Summary gross figures plus SCE supplemental lines", "EPA Summary does not include supplemental sources and nets offsets", "Links to EPA Summary G40, G50, G59, G72 to G75, G80, G81 and Offsets", "", "Public web page and inventory v3", "Gross reporting; offsets shown separately and never deducted", "Done"],
 ["M08", DATE, "Convention", "EPA Summary sheet", "EPA Net columns (I40, I50, I59, I72 to I75, H65, H66) are not used for reporting. EPA sheet itself not modified", "EPA tool deducts offsets from gross", "GHG Protocol Corporate Standard", "", "", "Offsets reported separately from the inventory", "Done"],
 ["M09", DATE, "Sheet structure", "All SCE input sheets", "v2: Status column (Placeholder, Agreed, Revised, Calculated) and Data quality column on every input row; data center PUE added (Activity Data B16); row references shifted accordingly", "EPA tool has no input status or data quality tracking", "Practice adapted from inventory management tools; joint accounting sessions in planning_v3.md", "", "SCE Consolidated Summary C18 and C19", "Transparency and accuracy principles", "Done"],
 ["M11", DATE, "New sheet", "SCE Entities", "Group structure: holding plus North_Pole_1 to North_Pole_8 LLC, ownership, partners, control, inclusion % under equity share, financial control and operational control; selected approach in B4", "EPA tool has no consolidation features", "GHG Protocol Corporate Standard, Chapter 3", "Ownership and control", "Consolidation and web page comparison (Session 2.10)", "Operational control selected; equity share shown as comparison", "Done"],
 ["M12", DATE, "New sheet", "SCE EEIO Factors", "Full EPA Supply Chain GHG Emission Factors v1.3 CO2e table (1,016 rows) plus CPI-U deflator", "EPA calculator has no spend based factors", "US EPA v1.3, DOI 10.23719/1531143; BLS CPI-U", "emission_factor_V1 CSV", "SCE AP Ledger", "Spend based method, Scope 3 Technical Guidance", "Done"],
 ["M13", DATE, "New sheet", "SCE AP Ledger", "FICTIONAL 2025 accounts payable ledger of North_Pole_5 LLC (Polar Procurement): invoices, fictional suppliers, amounts, FX, NAICS mapping, Scope 3 category, emissions", "Spend based Scope 3 needs purchase records", "Spend x deflator x EPA factor with margins; materials mapped to material NAICS codes, never toy manufacturing", "Invoice lines", "SCE Scope 3 Supplement categories 1 to 6", "All values placeholders until Session 2.8", "Done; placeholders"],
 ["M14", DATE, "Sheet change", "SCE Scope 3 Supplement and SCE Consolidated Summary", "Categories 1 to 6 now summed from the ledger; per gift placeholders removed; category 14 row added; ledger placeholder check added", "", "", "", "", "", "Done"],
 ["M15", DATE, "Data entry", "EPA Boundary Questions E17 to E43", "13 answers (Y or N) entered in the EPA validation cells; no formula, validation or format changed", "Session 2.1 boundary decisions", "EPA calculator workflow, step 1 (Define)", "", "Determines which EPA sheets are used", "Operational boundary per GHG Protocol Corporate Standard, Chapter 4", "Done"],
 ["M16", DATE, "New sheet", "SCE Boundary", "Reasons for each EPA boundary answer and the screening of all 15 Scope 3 categories", "EPA sheet has no field for reasons or Scope 3 screening", "GHG Protocol Scope 3 Standard, Chapter 6", "", "Inventory v3 and web page", "Exclusions justified", "Done"],
 ["M17", DATE, "Sheet change", "SCE Activity Data", "v5: Session 2.2 values agreed; workshop electricity per kg of product with gift mass rows (product, packaging, wrapping); coal split into power station (B31) and boilers (B32); CO2e coal factor (B33); plant average emission rate (B34); gift mass total (B35); references in other SCE sheets updated", "Session 2.2 decisions", "", "", "EPA Stationary Combustion, SCE Coal Mine Methane, SCE Scope 3 Supplement", "", "Done"],
 ["M18", DATE, "Data entry", "EPA Stationary Combustion F16 and F17 (Table 1)", "Two sources entered: NP2-PS coal power station and NP1-BLR coal heating boilers, bituminous coal in MMBtu, quantities linked by formula to SCE Activity Data B31 and B32; no EPA formula, validation or format changed", "Coal combustion is Scope 1 stationary combustion", "EPA calculator", "SCE Activity Data", "EPA Summary G32 and G40", "", "Done"],
 ["M19", DATE, "Sheet change", "SCE Activity Data rows 27 to 30; SCE Scope 3 Supplement rows 11 and 13", "v6: coal mass balance (coal mined = coal burned + change in stockpile); category 11 and 12 rows set to Reported", "Session 2.3 decisions", "GHG Protocol Scope 3 Standard: use phase of distributed fuels in category 11 minimum boundary", "", "SCE Coal Mine Methane, SCE Consolidated Summary", "Self produced fuel: upstream emissions are Scope 1, not category 3", "Done"],
 ["M20", DATE, "Note", "EPA Business Travel, Upstream Trans and Dist, Waste: cell A4", "Visible note that these sheets are intentionally empty: categories 4, 5 and 6 are calculated spend based in the SCE AP Ledger; no EPA formula, validation or format changed", "Avoid double counting while Boundary Questions answer Yes for these sources", "Spend based method (agreed default); switch to EPA sheets when activity data (tonne miles, distances, waste tonnage) become available, recorded as a methodology change", "", "EPA Summary G72 to G75 remain zero", "Completeness and transparency", "Done"],
 ["M21", DATE, "Sheet change", "SCE Activity Data rows 36 to 41 and B21", "v8: separate warehouse heating line (packaged gift volume, rack height, usable floor share, floor area, heat intensity, heat demand) added to heat demand; EPA source NP1-BLR description now includes warehouses", "Warehouse heating agreed as a separate line", "Floor area from stored volume; heat intensity from heat loss and degree days", "", "SCE Activity Data B21, B32; EPA Stationary Combustion F17", "", "Done"],
 ["M22", DATE, "Data entry", "EPA Summary E15, E17, E20, F21, H21, E23, E24, E25", "Organization information entered (name, address, reporting period, preparer, contact, date prepared marked draft)", "Required EPA input cells", "EPA calculator, Summary sheet", "Register EPA-01 to EPA-08", "", "", "Done"],
 ["M23", DATE, "Build process", "Whole workbook; new sheet SCE EPA Coverage", "v9: all decisions read from written registers (inputs, EPA input cells, EPA sheet coverage); the build stops if a register line cannot be applied or an input has no register line; coverage sheet shows the status of every EPA data entry sheet", "Make every update traceable to a written decision and visible when pending", "registers/*.csv", "Registers", "All SCE sheets and EPA input cells", "Documentation and quality management", "Done"],
 ["M24", DATE, "New sheet", "SCE Fleet", "Fleet fuel from freight demand: freight (gift materials, scrap, elf food, diesel, supplies), air and sea split, distances, fuel intensities, densities, fuel volumes in gallons", "EPA Mobile Sources needs fuel volumes; Santa's fleet fuel is derived from freight", "Freight x distance x fuel intensity", "Register inputs (SCE Fleet)", "EPA Mobile Sources F23 to F26", "Scope 1 mobile combustion", "Done"],
 ["M25", DATE, "Data entry", "EPA Mobile Sources rows 23 to 26 (Table 1)", "NP6-ICE (Ships and Boats - Diesel), NP6-AIR (Aircraft - Jet Fuel), NP3-MIN (Construction/Mining Equipment - Diesel Equipment), NP1-SNW (Industrial/Commercial Equipment - Diesel); fuel usage linked to SCE Fleet; no EPA formula, validation or format changed", "Session 2.4", "EPA calculator", "SCE Fleet", "EPA Summary G33 and G40", "", "Done"],
 ["M26", DATE, "Sheet change", "SCE Reindeer", "v11: herd of eight named reindeer; Finland reindeer enteric factor; deer manure CH4 factor; manure N2O (IPCC, solid storage); footprint per reindeer table and herd check; Consolidated Summary now links to B18", "Session 2.5", "IPCC 2006 Volume 4 Chapter 10; IPCC Emission Factor Database (Finland national inventory)", "Register inputs (SCE Reindeer)", "SCE Consolidated Summary C7", "Scope 1 owned livestock", "Done"],
 ["M27", "2026-12-02", "New sheet and data entry", "SCE Fire and SF6; EPA Fire Suppression E48, E52, A63; EPA Stationary Combustion row 18; SCE Activity Data rows 42 to 46", "Fire suppression (HFC-227ea in the data center, CO2 in the mine and power station) entered with EPA Option 2 (recharge); SF6 from switchgear as a supplemental line; wood fireplaces as EPA source NP1-WOOD; no EPA formula, validation or format changed", "Session 2.6 (delegated decisions D-2.6-01 to D-2.6-04)", "EPA calculator Option 2; IEC 62271-1 leak rate; NFPA 2001 design quantity", "Register inputs", "EPA Summary G32, G35, G40, G80; SCE Consolidated Summary C8", "Scope 1 fugitive and stationary; biogenic CO2 outside the scopes", "Done"],
 ["M28", "2026-12-02", "New sheet and rebuild", "SCE Procurement; SCE AP Ledger", "Ledger rebuilt from physical requirements (gift materials by agreed material mix, elf food, uniforms, reindeer feed, firewood, gases, fuels reconciled to SCE Fleet, servers, freight, waste) at decided prices, all invoices in USD; procurement key in column T; reconciliation table with a zero tolerance check", "Session 2.8: replace the 97 placeholder lines", "Spend based (EPA USEEIO v1.3 with margins, CPI-U deflator)", "Register inputs (SCE Procurement)", "SCE Scope 3 Supplement categories 1 to 6", "Scope 3 Standard, spend based method", "Done"],
 ["M29", "2026-12-02", "New sheets", "SCE Countries; SCE Franchises; SCE Scope 3 Supplement rows 11 to 13", "Category 11 (lifetime electricity of powered gifts x country grid) and category 12 (gift, packaging and wrapping mass x country treatment mix x EPA WARM based factors) for 236 countries with gap fill rules; category 14 average data for licensed mall Santas", "Session 2.9", "UN WPP 2024, Ember via OWID, World Bank What a Waste, EPA Emission Factors rows 303 to 339", "Country data files (SHA-256 in country_data_V1.md)", "SCE Scope 3 Supplement I11 to I13", "Scope 3 categories 11, 12 and 14", "Done"],
 ["M30", "2026-12-02", "Sheet change", "SCE Consolidated Summary", "SF6 line in Scope 1; checks for reconciliation and internal checks; count of delegated inputs; equity share comparison (rows 26 to 37)", "Session 2.10", "GHG Protocol Corporate Standard, Chapter 3", "", "Inventory v3 and web page", "Operational control reported; equity share shown for comparison", "Done"],
 ["M31", "2026-12-02", "Convention", "EPA Fire Suppression Table 3", "Table 3 (screening) not used: F115 adds SUM(F69:F104), which is in lb, to kg values before dividing by 1,000, overstating results by a factor of 2.2. Option 2 used instead. EPA sheet not modified", "EPA tool unit issue found in Session 2.6", "", "", "", "Accuracy principle", "Done"],
 ["M32", "2026-12-02", "Data rule", "SCE Countries column E", "A grid intensity of zero in the source data (Central African Republic, 2023) is treated as missing and gap filled with the world average", "A lifecycle intensity of zero is not physically possible", "D-2.9-07", "Country data file", "SCE Countries category 11", "Accuracy principle", "Done"],
 ["M33", "2026-12-02", "New sheets and sheet change", "SCE Gas Breakdown; SCE Entity View; SCE Uncertainty; SCE Consolidated Summary rows 38 to 57; SCE Countries columns AI to AQ", "Scope 1 by gas and source (seven gases); inventory by legal entity; uncertainty by line combined by error propagation (from registers/SCE_MSI_Register_Uncertainty_v1.csv); financial control comparison; intensity metrics; Extended Producer Responsibility quantities by country", "GHG Protocol Corporate Standard requires emissions by gas; completeness of the consolidation comparison; transparency", "EPA calculator source cells (Stationary rows 104 and 131, Mobile rows 275, 277, 288, 300); IPCC Approach 1", "Registers", "Inventory report, IMP, web site", "Corporate Standard chapters 3 and 9", "Done"],
 ["M34", "2026-12-02", "Sheet change", "SCE Activity Data row 28; SCE Scope 3 Supplement row 14", "Row 28 is Coal leaving the group, zero: every tonne mined is burned in group operations (D-2.3-R1); Scope 3 Supplement row 14 cleared", "Revision by the inventory lead", "", "", "SCE Coal Mine Methane", "", "Done"],
 ["M35", "2026-12-02", "Reporting year change", "EPA Summary E20, F21, H21; SCE EEIO Factors B5; SCE Activity Data (gifts); SCE Countries column C; SCE AP Ledger dates and invoice IDs; all SCE labels", "Reporting and base year changed from 2026 to calendar year 2025: CPI-U 2025 annual average 321.943 (deflator 0.9090, was 0.8795); gifts 8.23 billion from UN WPP 2024 mid 2025 population (was 8.3 billion, mid 2026); country populations mid 2025 (country_data_V2); ledger amounts unchanged, read as 2025 USD", "2026 is not complete at publication (D-BY-01 to D-BY-03)", "BLS CPI-U; UN WPP 2024 via Our World in Data", "Registers; country_data_V2", "Every result", "Corporate Standard chapter 5: base year is the earliest year with verifiable data", "Done"],
 ["M10", DATE, "Check", "SCE Consolidated Summary", "Publication gate: count of placeholders in reported lines (C18) and inventory status (C19)", "Prevent publishing proof of concept values", "COUNTIF over Status columns", "Status columns", "Publication decision", "", "Done"],
]
rows = [(1, [(1, "SCE Mod Log", "title")]),
        (2, [(1, "Record of all additions to the EPA Simplified GHG Emissions Calculator for the Santa Claus Enterprises 2025 base year inventory. No EPA sheet, formula, macro or validation was changed. SCE sheets have red tabs.", "note")])]
log = sorted(log, key=lambda r: int(r[0][1:]))
rows += table(4, log_hdr, [[(v, "text") for v in r] for r in log])
sh_log = (rows, [8, 11, 14, 22, 45, 38, 40, 22, 30, 30, 18])

# ---------- SCE Boundary ----------
BQ = [(r["cell"], r["label"], r["value"], r["reason"]) for r in REG_EPA if r["sheet"] == "Boundary Questions"]
S3S = [
 (1, "Purchased goods and services", "Relevant, reported", "SCE AP Ledger, spend based"),
 (2, "Capital goods", "Relevant, reported", "SCE AP Ledger, spend based"),
 (3, "Fuel and energy related activities", "Relevant, reported", "Upstream of purchased diesel, marine gas oil and jet fuel (ledger). Coal is self mined: its upstream sits in Scope 1"),
 (4, "Upstream transportation and distribution", "Relevant, reported", "Freight to the Arctic drop off port (ledger)"),
 (5, "Waste generated in operations", "Relevant, reported", "Landfill at the drop off port (ledger)"),
 (6, "Business travel", "Relevant, reported", "Elf supplier visits (ledger)"),
 (7, "Employee commuting", "Zero", "Elves live in the elf village beside the workshop and walk to work; there are no private cars or public transit at the Pole; snowmobiles and plows are company vehicles, in Scope 1"),
 (8, "Upstream leased assets", "Not applicable", "The only leased assets, the cargo aircraft, are operated by North_Pole_6, so their fuel is Scope 1 under operational control (Corporate Standard, appendix F)"),
 (9, "Downstream transportation and distribution", "Not applicable", "Gifts go straight from the Pole to homes in Santa's own sleigh; no carrier, warehouse or retailer outside the group handles them after they leave"),
 (10, "Processing of sold products", "Not applicable", "Gifts leave the workshop finished and wrapped; nobody processes them further"),
 (11, "Use of sold products", "Relevant, reported", "Santa is the producer; gifts that use power, by country (Session 2.9)"),
 (12, "End of life treatment of sold products", "Relevant, reported", "Gifts, packaging and wrapping, by country waste treatment mix (Session 2.9)"),
 (13, "Downstream leased assets", "Not applicable", "The group leases no assets to others; brand licences to mall Santas are franchises (category 14)"),
 (14, "Franchises", "Relevant, reported", "Mall Santas licensed by North_Pole_8 (Session 2.9)"),
 (15, "Investments", "Not relevant", "The group holds no investments outside its own companies; partly owned companies are consolidated under operational control and shown in the equity share and financial control comparisons"),
]
rows = [(1, [(1, "SCE Boundary", "title")]),
        (2, [(1, "Session 2.1 decisions (agreed 2026-12-02). Answers entered in the EPA Boundary Questions sheet (column E); reasons recorded here. Consolidation approach: operational control (SCE Entities B4).", "note")])]
rows.append((4, [(i + 1, h, "hdr") for i, h in enumerate(["EPA cell", "EPA question", "Answer", "Reason"])]))
for k, (cell, q, a, why) in enumerate(BQ):
    rows.append((5 + k, [(1, "Boundary Questions " + cell, "text"), (2, q, "text"), (3, a, "text"), (4, why, "text")]))
r0 = 5 + len(BQ) + 2
rows.append((r0, [(1, "Scope 3 category screening", "bold")]))
rows.append((r0 + 1, [(i + 1, h, "hdr") for i, h in enumerate(["Category", "Name", "Decision", "Reason or method"])]))
for k, (c_, nm, dec, why) in enumerate(S3S):
    rows.append((r0 + 2 + k, [(1, c_, "c_g"), (2, nm, "text"), (3, dec, "text"), (4, why, "text")]))
sh_bd = (rows, [26, 44, 20, 90])


# ---------- SCE EPA Coverage ----------
rows = [(1, [(1, "SCE EPA Coverage", "title")]),
        (2, [(1, "Status of every EPA data entry sheet, from registers/SCE_MSI_Register_EPACoverage_v1.csv. Every EPA cell entered by the group is listed in SCE_MSI_Register_EPAInputCells_v1.csv.", "note")])]
rows += table(4, ["EPA sheet", "Status", "Session", "Note", "Cells entered"], [[(r["epa_sheet"], "text"), (r["status"], "text"), (r["session"], "text"), (r["note"], "text"), (sum(1 for e in REG_EPA if e["sheet"] == r["epa_sheet"]), "c_g")] for r in REG_COV])
sh_cov = (rows, [26, 20, 10, 70, 14])

NEW = [("SCE Mod Log", sh_log), ("SCE Entities", sh_en), ("SCE Boundary", sh_bd), ("SCE EPA Coverage", sh_cov), ("SCE Activity Data", sh_ad), ("SCE Coal Mine Methane", sh_cm),
       ("SCE Reindeer", sh_rd), ("SCE Fleet", sh_fl), ("SCE Fire and SF6", sh_fs), ("SCE Procurement", sh_pr), ("SCE AP Ledger", sh_lg), ("SCE Countries", sh_cn), ("SCE Franchises", sh_fr), ("SCE Scope 3 Supplement", sh_s3), ("SCE Consolidated Summary", sh_cs), ("SCE Gas Breakdown", sh_gb), ("SCE Entity View", sh_ev), ("SCE Uncertainty", sh_un), ("SCE EEIO Factors", sh_ef)]

# ---------- assemble ----------
zin = zipfile.ZipFile(SRC)
st, S = add_styles(zin.read("xl/styles.xml").decode("utf-8"))
wbx = zin.read("xl/workbook.xml").decode("utf-8")
rels = zin.read("xl/_rels/workbook.xml.rels").decode("utf-8")
ct = zin.read("[Content_Types].xml").decode("utf-8")

existing_nums = [int(x) for x in re.findall(r'worksheets/sheet(\d+)\.xml', ct)]
next_num = max(existing_nums) + 1
next_rid = max(int(x) for x in re.findall(r'Id="rId(\d+)"', rels)) + 1
next_sid = max(int(x) for x in re.findall(r'sheetId="(\d+)"', wbx)) + 1

parts = {}
sheet_tags, rel_tags, ct_tags = [], [], []
for i, (name, (rows, widths)) in enumerate(NEW):
    n, rid, sid = next_num + i, next_rid + i, next_sid + i
    parts["xl/worksheets/sheet%d.xml" % n] = sheet_xml(rows, widths, S).encode("utf-8")
    sheet_tags.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (escape(name), sid, rid))
    rel_tags.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (rid, n))
    ct_tags.append('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % n)

assert '</sheets>' in wbx
wbx = wbx.replace('</sheets>', ''.join(sheet_tags) + '</sheets>', 1)
wbx = re.sub(r'<calcPr ([^>]*?)/>', lambda m: '<calcPr %s fullCalcOnLoad="1"/>' % m.group(1) if 'fullCalcOnLoad' not in m.group(1) else m.group(0), wbx, 1)
rels = rels.replace('</Relationships>', ''.join(rel_tags) + '</Relationships>', 1)
ct = ct.replace('</Types>', ''.join(ct_tags) + '</Types>', 1)


# ---------- EPA input cells from the register ----------
def sheet_path(name):
    rid = re.search(r'<sheet name="%s"[^>]*r:id="(rId\d+)"' % re.escape(escape(name)), wbx).group(1)
    t = re.search(r'Id="%s"[^>]*Target="([^"]+)"' % rid, rels) or re.search(r'Target="([^"]+)"[^>]*Id="%s"' % rid, rels)
    return "xl/" + t.group(1).lstrip("/").replace("xl/", "")
epa_parts = {}
for r in REG_EPA:
    path = sheet_path(r["sheet"])
    x = epa_parts.get(path) or zin.read(path).decode("utf-8")
    pat = re.compile(r'<c r="%s"( s="\d+")?(?: t="\w+")?\s*(?:/>|>.*?</c>)' % r["cell"], re.S)
    m = pat.search(x)
    assert m, "Register line %s: cell %s not found in %s" % (r["id"], r["cell"], r["sheet"])
    style = m.group(1) or ""
    if r["kind"] == "note":
        style = ' s="%d"' % S["tot"]
    if r["kind"] == "formula":
        inner, t = "<f>%s</f>" % escape(r["value"].lstrip("=")), ""
    elif r["kind"] == "number":
        inner, t = "<v>%s</v>" % r["value"], ""
    else:
        inner, t = "<is><t>%s</t></is>" % escape(r["value"]), ' t="inlineStr"'
    x = x[:m.start()] + '<c r="%s"%s%s>%s</c>' % (r["cell"], style, t, inner) + x[m.end():]
    epa_parts[path] = x
epa_parts = {k: v.encode("utf-8") for k, v in epa_parts.items()}
# coverage consistency checks
_names = {r["epa_sheet"] for r in REG_COV}
for r in REG_EPA:
    assert r["sheet"] in _names, "EPA cell %s on a sheet missing from the coverage register" % r["id"]
for r in REG_COV:
    n_cells = sum(1 for e in REG_EPA if e["sheet"] == r["epa_sheet"])
    if r["status"] == "Filled":
        assert n_cells > 0, "%s marked Filled but no register cells" % r["epa_sheet"]
    if r["status"] == "Intentionally empty":
        assert any(e["sheet"] == r["epa_sheet"] and e["kind"] == "note" for e in REG_EPA), "%s intentionally empty without a note" % r["epa_sheet"]
missing = {(r["sheet"], r["parameter"]) for r in REG_IN} - _used
assert not missing, "Register inputs not applied: %s" % missing
print("registers applied:", len(REG_IN), "inputs,", len(REG_EPA), "EPA cells;", "pending EPA sheets:", [r["epa_sheet"] for r in REG_COV if r["status"] == "Pending"])

replaced = {**epa_parts, "xl/styles.xml": st.encode("utf-8"), "xl/workbook.xml": wbx.encode("utf-8"),
            "xl/_rels/workbook.xml.rels": rels.encode("utf-8"), "[Content_Types].xml": ct.encode("utf-8")}
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        data = replaced.get(info.filename, zin.read(info.filename))
        zout.writestr(info, data)
    for name, data in parts.items():
        zout.writestr(name, data)
print("written", DST, "new sheets:", [n for n, _ in NEW])
