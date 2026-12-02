---
title: Santa Claus Enterprises GHG Inventory
subtitle: Decision registers
author: Robin Duchesneau
date: 2026-12-02
version: 1.1
status: active
source_files: SCE_MSI_Register_Inputs_v1.csv, SCE_MSI_Register_EPAInputCells_v1.csv, SCE_MSI_Register_EPACoverage_v1.csv
---

# Purpose

Every decision that changes the inventory workbook is written in one of these registers. The build script reads them; nothing is entered in the workbook by hand.

# Registers

| File | Content | One line per |
|---|---|---|
| SCE_MSI_Register_Inputs_v1.csv | Value, unit, status (Placeholder, Agreed, Delegated, Revised), data quality and note of every input in the SCE sheets | Input parameter |
| SCE_MSI_Register_EPAInputCells_v1.csv | Every cell entered in an EPA calculator sheet: sheet, cell, kind (text, number, formula, note), value, reason, decision date, Mod Log reference | EPA cell |
| SCE_MSI_Register_DecisionLog_v1.csv | Every answer agreed in a session, recorded immediately: question, decision, value, unit, and where it is applied (register or build) | Decision |
| SCE_MSI_Register_EPACoverage_v1.csv | Status of every EPA data entry sheet: Filled, Intentionally empty, Not applicable, Pending | EPA sheet |

# Rules

1. Each agreed answer is recorded immediately in the decision log, then in the input or EPA cell register when its sheet exists; the workbook is rebuilt once per session.
2. The build stops with an error if a register line cannot be applied (for example a wrong cell), if an input in the workbook has no register line, or if a register line matches no input.
3. A sheet marked Filled must have at least one register cell; a sheet marked Intentionally empty must carry a note.
4. Status Delegated marks a decision made by Claude under Robin's delegation (Sessions 2.6 to 2.10), pending his review.
5. Pending EPA sheets are printed at every build and shown in the SCE EPA Coverage sheet of the workbook.

# Build command

python3 scripts/build_epa_extended_v12.py ghg_estimation_tool/calculator_tool.xlsm ghg_estimation_tool/SCE_MSI_Calculator_EPAExtended_v12.xlsm emission_factor_V1/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv registers country_data_V1

Then recalculate for checking: libreoffice-python scripts/recalc_libreoffice.py <built.xlsm> <recalculated.xlsx>
