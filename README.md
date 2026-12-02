---
title: Santa Claus Enterprises GHG Inventory
subtitle: A fictional company, real carbon accounting. Base year 2025.
author: Robin Duchesneau
date: 2026-12-02
version: 2.0
status: published
---

# What this is

The first corporate greenhouse gas inventory of Santa Claus Enterprises, base year 2025 (calendar year 2025, Christmas Eve 2025 included). The company is invented; the methods are the real ones: GHG Protocol Corporate Standard, Scope 2 Guidance and Scope 3 Standard, calculated in the US EPA Simplified GHG Emissions Calculator, extended with documented sheets for what the calculator does not cover.

**Web page:** https://rbndchsn.github.io/Santa_GHG/

| Scope | t CO₂e |
|---|---|
| Scope 1 | 15,923,649 |
| Scope 2 | 0 |
| Scope 3 | 31,699,490 |
| Gross total | 47,623,139 |

# Repository

| Folder | Content |
|---|---|
| docs/ | The web page (GitHub Pages), generated from data/ |
| data/ | Published figures: inventory.json, scope1.csv, scope3.csv, countries.csv, ledger.csv (171 fictional invoices), herd.csv, validation.json |
| workbook/ | The extended EPA calculator (SCE_MSI_Calculator_EPAExtended_v15.xlsm, with the SCE Mod Log) and the unmodified EPA original |
| registers/ | Every decision: inputs, EPA cells entered, EPA sheet coverage, decision log |
| scripts/ | Build, recalculation, export, independent validation, page build |
| reports/ | Inventory report, Inventory Management Plan, net zero memo |
| emission_factor_V1/, country_data_V2/ | Source datasets with SHA-256 checksums (country data: mid 2025 population) |

# Reproduce

```
python3 scripts/build_epa_extended_v15.py workbook/calculator_tool.xlsm workbook/rebuilt.xlsm emission_factor_V1/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv registers country_data_V2
libreoffice-python scripts/recalc_libreoffice.py workbook/rebuilt.xlsm rebuilt_recalc.xlsx
python3 scripts/export_data.py rebuilt_recalc.xlsx workbook/rebuilt.xlsm registers data
python3 scripts/validate_inventory.py --write
python3 scripts/build_site.py
```

The validation script needs only the Python standard library. It recomputes every reported figure from the registers and the source data, without the workbook, and runs on every push.

# Status

The reporting and base year is calendar year 2025: 2026, including its Christmas Eve, is not complete at publication (decision D-BY-01). Sessions 2.0 to 2.5 were agreed jointly by the inventory lead; Sessions 2.6 to 2.10 were decided under his delegation and are listed in registers/SCE_MSI_Register_DecisionLog_v1.csv for review.

# Contribute

Next steps open to collaborators: target setting (SBTi Corporate Net-Zero Standard V2.0), third party assurance, ESG disclosure mapping, Extended Producer Responsibility reporting, supplier specific data. Open an issue or a pull request.
