---
title: Santa Claus Enterprises GHG Inventory
subtitle: Scope 3 spend based emission factors, version 1
author: Robin
date: 2026-12-01
version: 1.0
status: draft, CO2e factor file in place and verified
source_files: SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv, SupplyChainGHGEmissionFactors_v1.3.0_NAICS_byGHG_USD2022.csv
---

# Decision

Scope 3 defaults to the spend based method (1). Emission factors come from the US EPA Supply Chain Greenhouse Gas Emission Factors, the published output of the USEEIO model (2).

# Dataset

| Item | Value |
|---|---|
| Name | Supply Chain Greenhouse Gas Emission Factors v1.3 by NAICS-6 |
| Publisher | US EPA, Office of Research and Development |
| Version | 1.3.0, last updated 2024-07-05 |
| DOI | https://doi.org/10.23719/1531143 |
| Coverage | 1,016 US commodities, 2017 NAICS 6 digit codes |
| Unit | kg CO₂e per 2022 US dollar, purchaser price |
| GWP | AR5 100 year (consistent with the EPA calculator and this inventory) |
| Status | Latest EPA release. EPA has not issued a newer version; a third party continuation (v1.4, 2024 USD) exists but is not an EPA publication, so it is not used |

Files to store in this folder:

1. SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv (factors in CO₂e). https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv
2. SupplyChainGHGEmissionFactors_v1.3.0_NAICS_byGHG_USD2022.csv (factors by gas). https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_byGHG_USD2022.csv
3. Aboutv1.3SupplyChainGHGEmissionFactors.docx (documentation). https://pasteur.epa.gov/uploads/10.23719/1531143/documents/Aboutv1.3SupplyChainGHGEmissionFactors.docx

# Inflation adjustment

The factors are in 2022 dollars; Santa's spend is in 2026 dollars. Spend must be deflated to 2022 dollars before applying the factor, otherwise emissions are overstated by the amount of inflation.

| Index | Value | Source |
|---|---|---|
| CPI-U, US city average, all items, 2022 annual average | 292.655 | BLS (3) |
| CPI-U, 2026, average of January to October | 332.769 | BLS monthly releases (3) |
| Inflation factor, 2022 to 2026 | 1.1371 | 332.769 / 292.655 |
| Deflator applied to 2026 spend | 0.8795 | 292.655 / 332.769 |

Formula:

Emissions (kg CO₂e) = Spend (2026 USD) × 0.8795 × Factor (kg CO₂e per 2022 USD)

Notes:

- The 2026 figure uses the ten months published to date. Replace it with the full 2026 annual average when BLS publishes December 2026 data (January 2027). Expected change is under 1%.
- CPI-U measures consumer prices. Commodity specific Producer Price Indexes (for example, games, toys and children's vehicles) are more precise for purchased goods. CPI-U is used for simplicity and consistency; switching to PPI is a methodology change under the recalculation policy.
- Factors are purchaser price (including margins). Spend must therefore be what Santa actually pays, including transport and trade margins.

# Mapping of Santa's purchases (to complete)

| Purchase | Candidate NAICS-6 | Spend 2026 USD | Note |
|---|---|---|---|
| Toy materials (plastics, wood, textiles, electronics) | To select per material | Open question | Largest Scope 3 line |
| Wrapping paper | Paper product manufacturing | Open question | |
| Elf food | Food manufacturing and farm products | Open question | |
| Reindeer feed (hay) | Farm products | Open question | |
| Uniforms and red suits | Apparel manufacturing | Open question | |
| Capital goods (category 2) | Construction, machinery | Open question | |

Gifts purchased by humans are outside Santa's boundary and are never mapped here.

# References

1. World Resources Institute and WBCSD, Technical Guidance for Calculating Scope 3 Emissions, version 1.0, 2013.
2. US EPA, Supply Chain Greenhouse Gas Emission Factors v1.3 by NAICS-6, 2024. https://doi.org/10.23719/1531143
3. US Bureau of Labor Statistics, Consumer Price Index for All Urban Consumers (CPI-U), US city average, all items, not seasonally adjusted, 1982-84=100.

# Download record

- **Date:** 2026-12-01 (local), 2026-12-02 UTC.
- **Method:** fetched from pasteur.epa.gov in the Claude desktop browser; checksums computed on the bytes served by EPA. Files saved through the browser's download function; placement in this folder pending (see status).
- **Status (2026-12-01):** CO2e file placed in this folder; SHA-256 matches the source (6025a14c...c002f). By GHG CSV and documentation docx not placed; optional, since the inventory uses the CO2e file only.

| File | Source URL | Size (bytes) | Data rows | SHA-256 |
|---|---|---|---|---|
| SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv | https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_CO2e_USD2022.csv | 123,481 | 1,016 | 6025a14c4fe16675735efba1683030e4d36011e3973f3c4261f8231aa69c002f |
| SupplyChainGHGEmissionFactors_v1.3.0_NAICS_byGHG_USD2022.csv | https://pasteur.epa.gov/uploads/10.23719/1531143/SupplyChainGHGEmissionFactors_v1.3.0_NAICS_byGHG_USD2022.csv | 2,553,711 | 18,288 | 963952e5911dd5c5a4408172192b327c1583b5491a5b80c2d7cb03260411ee16 |
| Aboutv1.3SupplyChainGHGEmissionFactors.docx | https://pasteur.epa.gov/uploads/10.23719/1531143/documents/Aboutv1.3SupplyChainGHGEmissionFactors.docx | 36,118 | n/a | 15c6d98e95281a6b1db209556581ee70ef7ffad47c6a21b8753d50a23f26e1cd |

## Column headers (both CSV files)

1. 2017 NAICS Code
2. 2017 NAICS Title
3. GHG
4. Unit
5. Supply Chain Emission Factors without Margins
6. Margins of Supply Chain Emission Factors
7. Supply Chain Emission Factors with Margins
8. Reference USEEIO Code

## First three data rows

CO2e file (unit: kg CO2e/2022 USD, purchaser price; columns: without margins, margins, with margins):

| NAICS | Title | Without margins | Margins | With margins | USEEIO code |
|---|---|---|---|---|---|
| 111110 | Soybean Farming | 0.488 | 0.044 | 0.532 | 1111A0 |
| 111120 | Oilseed (except Soybean) Farming | 0.488 | 0.044 | 0.532 | 1111A0 |
| 111130 | Dry Pea and Bean Farming | 0.809 | 0.04 | 0.848 | 1111B0 |

By GHG file (unit: kg/2022 USD, purchaser price; one row per commodity and gas, 18 gases):

| NAICS | Title | Gas | Without margins | Margins | With margins | USEEIO code |
|---|---|---|---|---|---|---|
| 111110 | Soybean Farming | HFC-23 | 3.23e-09 | 1.34e-09 | 4.57e-09 | 1111A0 |
| 111110 | Soybean Farming | Carbon dioxide | 1.34e-01 | 3.78e-02 | 1.72e-01 | 1111A0 |
| 111110 | Soybean Farming | HFC-236fa | 1.44e-10 | 2.02e-10 | 3.45e-10 | 1111A0 |

## Verification

- CO2e file has exactly 1,016 data rows, matching the 1,016 commodities stated by EPA.
- Factor columns confirmed in kg CO2e per 2022 USD, purchaser price, both without and with margins. The inventory uses the **with margins** column, because Santa's spend is at purchaser price.
- By GHG file: 18,288 rows = 1,016 commodities x 18 gases.
