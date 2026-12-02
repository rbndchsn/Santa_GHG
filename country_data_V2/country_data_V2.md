---
title: Santa Claus Enterprises GHG Inventory
subtitle: Country level data, version 2
author: Robin Duchesneau
date: 2026-12-02
version: 2.0
status: draft, data in place and verified
source_files: SCE_MSI_Data_CountryPopGrid_v2.csv, SCE_MSI_Data_CountryWaste_v1.csv, country_data_V1/country_data_V1.md
---

# Purpose

Country level inputs for Scope 3 categories 11 (use of gifts that use power) and 12 (end of life of gifts, packaging and wrapping). Gifts per country equal population (one gift per human). The same data feed Santa's separate Extended Producer Responsibility (EPR) project.

# Files

| File | Content | Rows | SHA-256 |
|---|---|---|---|
| SCE_MSI_Data_CountryPopGrid_v2.csv | ISO3 code, country, population 2025, grid carbon intensity (g CO₂e/kWh), grid data year | 236 countries | 8810e2d38381335314f5f2d5f3ff6ea6ac0ebafbf2f0f5733dc221fbae07b6be |
| SCE_MSI_Data_CountryWaste_v1.csv | ISO3 code, MSW data year, treatment shares of municipal solid waste (13 routes), share of uncollected waste openly burned, EPR presence (any, packaging, WEEE, batteries) | 217 countries (row 2 holds the World Bank variable names) | db49dd0e695e934e7c1be016977693586104c165baaf427a9d354514d9ef333d |

Checksums were computed after writing to this folder. The 2025 population values were extracted in the browser from the same Our World in Data series; a SHA-256 of the 236 sorted ISO3,population pairs computed in the browser (e307a5344a53...65b58745) matched the values written here. The waste file is unchanged from version 1.

# Sources

1. **Population, 2025:** United Nations, World Population Prospects 2024, medium variant, mid 2025, via Our World in Data (population with UN projections), retrieved 2026-12-02. Sum of the 236 countries: 8,228,810,343 (UN world total 8,231,613,067; difference of 0.03% from areas without an ISO3 code, for example Kosovo). Version 1 held mid 2026 values; replaced when the reporting year changed to calendar year 2025.
2. **Grid carbon intensity:** Ember (2026), via Our World in Data, "Lifecycle carbon intensity of electricity", latest year per country (mostly 2024 or 2025), retrieved 2026-12-02. License CC BY 4.0. World average 458.29 g CO₂e/kWh (2025, matching the reporting year).
3. **Waste treatment and EPR:** World Bank, What a Waste Global Database, version 4 (What a Waste 3.0), country dataset updated 2026-03-11, retrieved 2026-12-02. License CC BY 4.0. Supersedes What a Waste 2.0 (2018).

# Coverage and gaps

- **Grid intensity:** 213 of 236 countries; 99.98% of population. The 23 missing are small territories: use the world average (458.29) and flag as proxy.
- **Waste treatment:** 179 countries with at least one treatment share; 88.5% of population. Missing countries (for example Nigeria, Pakistan, Philippines partly) need a fill rule: regional average by World Bank region. To be agreed in Session 2.9.
- Treatment shares do not always sum to 1 (unaccounted and uncollected waste are separate routes). Normalization rule to be agreed in Session 2.9.
- Two codes appear only in the waste file: CHI (Channel Islands) and XKX (Kosovo); population file uses GGY and JEY separately and has no Kosovo row.

# Method notes

- **Lifecycle versus operational grid factors:** Ember's intensity is lifecycle (includes upstream fuel supply and plant construction). The Scope 3 Standard minimum boundary for category 11 is the end users' Scope 1 and Scope 2, which strictly calls for combustion only (operational) factors. Lifecycle factors are higher, so results are conservative. Decision for Session 2.9: keep lifecycle with disclosure, or source operational factors.
- **IEA factors not used:** their license does not allow publication on a public website.
- **EPR flags:** the World Bank file includes an "EPR Input sheet" and per country EPR presence for packaging, WEEE and batteries. Useful for the separate EPR project.

# References

1. United Nations, Department of Economic and Social Affairs, Population Division, World Population Prospects 2024.
2. Ember, Yearly Electricity Data (2026), processed by Our World in Data.
3. World Bank, What a Waste 3.0 Global Database, version 4, 2026. https://datacatalog.worldbank.org/search/dataset/0039597
