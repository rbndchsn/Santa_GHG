---
title: Santa Claus Enterprises Greenhouse Gas Inventory
subtitle: Base year 2025 (calendar year 2025), corporate inventory (Scope 1, 2 and 3)
author: Robin Duchesneau
date: 2026-12-02
version: 1.0 (supersedes SCE_MSI_Inventory_BaseYear2026_v3.md, version 3.2)
status: complete; decisions of 2026-12-02 pending inventory lead review
source_files: ghg_estimation_tool/SCE_MSI_Calculator_EPAExtended_v15.xlsm, Santa_GHG_IMP_v3.md (version 5.1), registers/SCE_MSI_Register_DecisionLog_v1.csv, country_data_V2
---

# Read this first

Santa Claus Enterprises is fictional. The accounting is not. Every rule applied here comes from the GHG Protocol Corporate Standard (1), the Scope 2 Guidance (2), the Scope 3 Standard and its Technical Guidance (3, 4), and every number is calculated in the US EPA Simplified GHG Emissions Calculator (5), extended with documented sheets for the sources the calculator does not cover. The activity data are invented but internally consistent: every coal ton, gallon, invoice and gift traces back to a written decision in the registers and reconciles with the rest of the model.

The reporting period is calendar year 2025 (January 1 to December 31, 2025), which includes Christmas Eve 2025. It is also the base year. All figures are metric tons of CO₂ equivalent (t CO₂e), gross, with IPCC AR5 100 year global warming potentials (6). Mt means million tonnes.

# Headline results

| Scope | t CO₂e | Share of gross total |
|---|---|---|
| Scope 1 | 15,923,649 | 33.4% |
| Scope 2, location based | 0 | 0.0% |
| Scope 2, market based | 0 | 0.0% |
| Scope 3 (reported categories) | 31,699,490 | 66.6% |
| **Gross total (Scope 1 + 2 + 3)** | **47,623,139** | **100%** |
| Memo: biogenic CO₂ (wood fireplaces) | 84,358 | Outside the scopes |
| Memo: offsets purchased | 0 | Never deducted |

Santa delivered 8.23 billion gifts in 2025, one per human. The group's footprint is about 5.8 kg CO₂e per gift, of which 1.9 kg is Scope 1 at the Pole and 3.9 kg is the value chain.

# Organization and boundaries

## Organizational boundary

The group consolidates on **operational control** (1). Equity share is shown for comparison in section 8.

| Entity | Activity | Santa ownership | Partner | Operational control |
|---|---|---|---|---|
| Santa Claus Enterprises | Holding company | 100% | | Yes |
| North_Pole_1 LLC | Workshop, elf village, warehouses | 100% | | Yes |
| North_Pole_2 LLC | Coal power station and geothermal plant | 60% | Mrs. Claus Family Trust (40%) | Yes |
| North_Pole_3 LLC | Underground coal mine (secret location) | 49% | Krampus Holdings (51%) | Yes, operating agreement |
| North_Pole_4 LLC | Naughty or Nice data center | 50% | Tooth Fairy Ventures (50%) | Yes, Santa staffs and powers it |
| North_Pole_5 LLC | Polar Procurement (purchasing) | 100% | | Yes |
| North_Pole_6 LLC | Fleet: icebreakers, leased cargo aircraft, sleigh | 100% | | Yes |
| North_Pole_7 LLC | Reindeer ranch | 100% | | Yes |
| North_Pole_8 LLC | Brand licensing to mall Santas | 100% | | Yes |

## Operational boundary

- **Scope 1:** coal power station and boilers, wood fireplaces, fleet fuels, coal mine methane, fire suppression gases, SF₆ in switchgear, reindeer.
- **Scope 2:** none. Every kWh and every unit of heat used by the group is generated inside the boundary (coal and geothermal at North_Pole_2, boilers at North_Pole_1), so it is already Scope 1 (2).
- **Scope 3:** categories 1 to 6, 11, 12 and 14 reported. Categories 7 to 10, 13 and 15 are zero, not applicable or not relevant (table in section 5).
- **Outside the boundary:** gifts that people buy for each other; children's letters (they are not purchase orders); cookies, milk and carrots left out by households (gifts the group does not order, choose or pay for, and over which it has no control).

# Scope 1: direct emissions

| Source | Entity | Method | t CO₂e |
|---|---|---|---|
| Coal combustion, power station and heating boilers | North_Pole_2, North_Pole_1 | EPA Stationary Combustion, bituminous coal, 133.1 million mmBtu (5.34 million short tons) | 12,505,955 |
| Coal mine methane, mining and post mining | North_Pole_3 | IPCC Tier 1 underground (7) | 1,861,987 |
| Mobile combustion: icebreakers, leased cargo aircraft, mining equipment, snowplows | North_Pole_6, North_Pole_3, North_Pole_1 | EPA Mobile Sources; fuel derived from freight demand | 1,472,469 |
| Fire suppression (HFC-227ea in the data halls, CO₂ in the mine and power station) | North_Pole_4, North_Pole_3, North_Pole_2 | EPA Fire Suppression, Option 2 (recharge) | 80,784 |
| SF₆ from gas insulated switchgear | North_Pole_2, North_Pole_4 | Nameplate x 1% leak x GWP 23,500 | 1,410 |
| Wood fireplaces (CH₄ and N₂O) | North_Pole_1 | EPA Stationary Combustion, wood and wood residuals | 1,040 |
| Reindeer (enteric CH₄, manure CH₄ and N₂O) | North_Pole_7 | IPCC Tier 1, reindeer specific enteric factor (8, 9) | 4.65 |
| **Total Scope 1** | | | **15,923,649** |

Key drivers:

- **Energy demand.** Workshop electricity of 9.88 TWh (1.5 kWh per kg of product), data center electricity of 4.53 TWh (0.25 kWh of IT energy per person per check, two checks, PUE 1.1) and heat of 13.83 TWh (3 MWh per elf plus 1.48 TWh for 14.8 km² of warehouses at +5°C). Geothermal covers 36% of fuel energy; coal covers the rest at 33% (power) and 80% (heat) efficiency.
- **Mass balance.** All 5.34 million short tons of coal mined in 2025 were burned in group operations. No coal leaves the group.
- **Fleet.** 11.95 Mt of freight move from the Arctic drop off port to the Pole: 11.30 Mt by icebreaker (1,500 km) and 0.66 Mt of electronics and batteries by leased cargo aircraft (1,300 km). The sleigh burns no fuel.
- **The herd.** Dasher, Dancer, Prancer, Vixen, Comet, Cupid, Donder and Blitzen each emit 0.58 t CO₂e a year.

# Scope 1 by greenhouse gas

| Gas | Metric tons of gas | GWP (AR5) | t CO₂e | Share |
|---|---|---|---|---|
| CO₂ | 13,858,968 | 1 | 13,858,968 | 87.0% |
| CH₄ | 68,319 | 28 | 1,912,928 | 12.0% |
| N₂O | 262.5 | 265 | 69,563 | 0.4% |
| HFC-227ea | 24.1 | 3,350 | 80,781 | 0.5% |
| SF₆ | 0.06 | 23,500 | 1,410 | 0.01% |
| PFCs, NF₃ | 0 | | 0 | 0% |
| **Total Scope 1** | | | **15,923,649** | **100%** |

Carbon dioxide comes from coal, fleet fuels and the CO₂ fire systems; methane mainly from the mine (66,500 t of gas), then coal combustion, the icebreakers and the reindeer; HFC-227ea from the data hall fire suppression; SF₆ from switchgear. Biogenic CO₂ from wood (84,358 t) is reported separately. Scope 3 is calculated in CO₂e only, because spend based and average data factors are not split by gas (workbook sheet SCE Gas Breakdown).

# Scope 2: purchased energy

Zero under both methods. There is no grid at 90° North, and the group buys no electricity, heat, steam or cooling anywhere, including at the drop off port, where cargo moves directly from ship to icebreaker. Internal supply from North_Pole_2 is valued at the plant average mix (about 64% coal, 36% geothermal; 0.622 t CO₂e per MWh delivered) with no allocation of geothermal attributes and no certificates (2). Scope 2 appears only in the equity share comparison (section 8).

# Scope 3: value chain emissions

| Category | t CO₂e | Method | Status |
|---|---|---|---|
| 1 Purchased goods and services | 15,463,512 | Spend based, EPA USEEIO v1.3 with margins (10), 2025 USD deflated to 2022 USD with CPI-U (11) | Reported |
| 2 Capital goods | 682,030 | Spend based | Reported |
| 3 Fuel and energy related activities | 108,768 | Spend based, upstream of purchased fuels | Reported |
| 4 Upstream transportation and distribution | 1,039,310 | Spend based: ocean freight, trucking, port handling | Reported |
| 5 Waste generated in operations | 76,687 | Spend based: production scrap and elf village waste | Reported |
| 6 Business travel | 5,211 | Spend based | Reported |
| 7 Employee commuting | 0 | Elves live in the elf village beside the workshop and walk to work; there are no private cars or public transit at the Pole; snowmobiles and plows are company vehicles, in Scope 1 | Zero |
| 8 Upstream leased assets | | The only leased assets, the cargo aircraft, are operated by North_Pole_6, so their fuel is Scope 1 under operational control (Corporate Standard, appendix F) | Not applicable |
| 9 Downstream transportation | | Gifts go straight from the Pole to homes in Santa's own sleigh; no carrier, warehouse or retailer outside the group handles them after they leave | Not applicable |
| 10 Processing of sold products | | Gifts leave the workshop finished and wrapped; nobody processes them further | Not applicable |
| 11 Use of products | 9,298,195 | Average data by country: lifetime electricity of powered gifts x grid | Reported |
| 12 End of life treatment | 4,996,363 | Average data by country: material mass x treatment mix x EPA WARM based factors | Reported |
| 13 Downstream leased assets | | The group leases no assets to others; brand licences to mall Santas are franchises (category 14) | Not applicable |
| 14 Franchises | 29,414 | Average data: energy per mall Santa grotto | Reported |
| 15 Investments | | The group holds no investments outside its own companies; partly owned companies are consolidated under operational control and shown in the equity share and financial control comparisons | Not relevant |
| **Total Scope 3** | **31,699,490** | | |

Santa does not sell the gifts, yet categories 11 and 12 are reported: the group is the producer, and the use and disposal of what it makes are part of its value chain (3).

## Category 1: what Santa buys

| Purchase | t CO₂e |
|---|---|
| Woven fabrics (plush, felt, cotton) | 3,823,361 |
| Polypropylene and ABS resin | 2,955,186 |
| Elf food (prepared meals, candy, bakery, milk, vegetables) | 2,054,962 |
| Folding paperboard gift boxes | 1,693,223 |
| Electronics (batteries, semiconductors, circuit assemblies) | 2,874,748 |
| Wrapping paper, ribbon and tags | 673,597 |
| Paper for books, games and puzzles | 672,953 |
| Sawn lumber, steel, paints | 556,725 |
| Services, uniforms, maintenance, firewood, gases, reindeer feed | 158,756 |
| **Total** | **15,463,512** |

The fictional accounts payable ledger of North_Pole_5 LLC holds 171 invoices in USD, dated in 2025. Amounts are 2025 USD; the EPA factors are in 2022 USD, so every amount is multiplied by the CPI-U ratio 292.655 / 321.943 = 0.9090 (2022 and 2025 annual averages) before the factor is applied (11). Each invoice is mapped to the NAICS code of the material bought, never to toy manufacturing, so the workshop's own emissions are not counted twice. Quantities follow the agreed activity data (gift mass and material mix with 5% production scrap, 0.4 t of food per elf, fuels from the fleet model, freight and waste tonnages) and are reconciled line by line: all 43 procurement lines match.

## Categories 11 and 12 by country

Gifts follow the mid 2025 population (UN World Population Prospects 2024 (12)): 8.23 billion. Category 11 assumes 20% of gifts use electricity, 4 kWh a year for three years, at each country's lifecycle grid intensity (Ember via Our World in Data (13)). Category 12 applies each country's waste treatment mix (World Bank What a Waste (14)) to 1.15 kg per gift (0.8 kg product, 0.25 kg box, 0.1 kg wrapping), at 0.15 kg CO₂e per gift if recycled, 0.53 kg if landfilled and 1.08 kg if burned.

| Country | Gifts (million) | Grid (g CO₂e/kWh) | Category 11 (kt) | Category 12 (kt) |
|---|---|---|---|---|
| India | 1,464 | 670 | 2,355 | 775 |
| China | 1,416 | 525 | 1,786 | 1,328 |
| Indonesia | 286 | 680 | 467 | 142 |
| United States | 347 | 384 | 320 | 174 |
| Bangladesh | 176 | 696 | 294 | 91 |
| Nigeria | 238 | 456 | 260 | 144 |
| Pakistan | 255 | 347 | 212 | 155 |
| Philippines | 117 | 588 | 165 | 62 |
| Egypt | 118 | 563 | 160 | 57 |
| Russia | 144 | 450 | 155 | 75 |
| All 236 countries | 8,230 | | 9,298 | 4,996 |

End of life ranges from 0.37 to 1.06 kg CO₂e per gift depending on how a country treats its waste. Countries that burn more waste score higher, because plastics and synthetic textiles release fossil CO₂ when burned. 144 countries, receiving 92% of the gifts, have an Extended Producer Responsibility scheme; the same country data serve Santa's separate EPR reporting. Quantities placed on the markets in 2025: 2,057,500 t of gift boxes, 823,000 t of wrapping, 395,040 t of electrical and electronic parts and 263,360 t of batteries.

# Consolidation approaches compared

| Line | Operational control (reported) | Equity share | Financial control |
|---|---|---|---|
| Scope 1 | 15,923,649 | 11,314,618 | 13,951,894 |
| Scope 2 | 0 | 3,020,844 | 0 |
| Scope 3 | 31,699,490 | 31,699,490 | 33,630,738 |
| **Gross total** | **47,623,139** | **46,034,952** | **47,582,631** |

Under equity share, the partners keep their shares of the power station (40%), the mine (51%) and the data center (50%). Scope 2 appears because the workshop and the data center then buy electricity from the 40% of the power station that belongs to the Mrs. Claus Family Trust. Under financial control, Santa has no financial control of the mine: its Scope 1 emissions move to Scope 3 category 3 as the upstream emissions of the coal Santa buys from it, and the data center joint venture is included at 50%. The totals barely change; the scopes do. Scope 3 is kept equal to operational control under equity share for simplicity.

# Intensity metrics

| Metric | Value |
|---|---|
| Gross emissions per gift | 5.79 kg CO2e per gift |
| Scope 1 per gift | 1.93 kg CO2e per gift |
| Gross emissions per elf | 11.6 t CO2e per elf |
| Power station rate (coal and geothermal mix) | 0.622 t CO2e per MWh delivered |
| Naughty or Nice check per person | 171 g CO2e per person per check |
| Fleet emissions per tonne of freight to the Pole | 123 kg CO2e per tonne |
| Fleet emissions per tonne km | 82.7 g CO2e per tonne km |
| Categories 1 to 6 per USD spent | 0.340 kg CO2e per USD 2025 |

# Base year and recalculation policy

- **Base year:** calendar year 2025, fixed; the group's first inventory. It is the most recent complete year for which data can be verified; 2026 could not be used because the year, and its Christmas Eve, is not complete at publication.
- **Threshold:** recalculation when structural changes, methodology changes or errors change base year emissions by 5% or more, individually or cumulatively (1).
- **Not a trigger:** organic growth (more humans, more gifts).
- **Already in the base year:** the geothermal plant. It cannot be claimed as a future reduction.
- **Available as future reductions:** coal mine methane capture (intended when it can be done without revealing the mine's location), combined heat and power, more geothermal, material changes.

# Data quality and uncertainty

| Source | Data quality | Indicative uncertainty | Main driver |
|---|---|---|---|
| Coal combustion | Modeled from energy demand; EPA factors | ±15% | Energy intensities and efficiencies, not metered coal |
| Coal mine methane | IPCC Tier 1 average for unknown depth | -50% to +40% | IPCC range 10 to 25 m³ per tonne |
| Mobile combustion | Modeled from freight demand | ±25% | Fuel intensities in ice |
| Fire suppression and SF₆ | Engineering estimates and default leak rates | ±50% | Installed quantities, actual recharge |
| Reindeer | Country specific enteric factor | ±30% | Small herd, reindeer specific factor |
| Scope 3 categories 1 to 6 | Spend based, US average factors, fictional prices | ±50% or more | Prices, factor representativeness for non US suppliers |
| Category 11 | Average data | ±50% | Share of powered gifts, use per gift, lifecycle grid factors |
| Category 12 | Average data; 11.4% of people in countries without waste data | ±40% | Treatment mix, material proxies |
| Category 14 | Average data | ±50% | Grotto energy, licensee count |

Combined by error propagation assuming independent lines (IPCC Approach 1), the gross total is uncertain by about -20% / +24% (Scope 1 -13% / +13%, Scope 3 -29% / +35%). The ranges per line are expert judgments of about a 95% interval, not statistical results; no Monte Carlo analysis was performed for the base year (workbook sheet SCE Uncertainty). The largest improvement opportunities are supplier specific data for fabrics, resin, electronics and gift boxes (together 11.3 Mt), metered coal, and combustion only grid factors for category 11.

# Quality control

- Every value enters the workbook from a written register; nothing is typed by hand. The build stops on any missing or unapplied line.
- Every build is fully recalculated and checked: no placeholders, no formula errors, all procurement lines reconciled, fire suppression and material checks passing.
- Independent hand checks matched: stationary combustion (within 0.02%), mine methane, fleet, reindeer, fire suppression, SF₆, the full ledger recomputed from the EPA factor file, categories 12 and 14, and the equity share comparison.
- **Data correction.** The grid dataset gives the Central African Republic 0 g CO₂e per kWh, which is impossible on a lifecycle basis; the value is treated as missing and replaced by the world average (category 11 +6,065 t).
- **Finding on the EPA tool.** Table 3 (screening method) of the EPA Fire Suppression sheet sums results in pounds into a total in metric tons without converting pounds to kilograms, which overstates emissions 2.2 times. The inventory uses Option 2 (simplified material balance), which converts correctly. The EPA sheet was not modified.

# Status of decisions

Sessions 2.0 to 2.5 were agreed jointly by the inventory lead. Sessions 2.6 to 2.10 (fugitive gases, Scope 2, the ledger, categories 11, 12 and 14, consolidation) were decided on 2026-12-02 under the lead's delegation and are pending his review: 74 inputs carry the status Delegated, and each decision is listed with its reasoning in the decision log (D-2.6-01 to D-2.10-03).

On 2026-12-02 the inventory lead also changed the reporting and base year from 2026 to calendar year 2025 (D-BY-01). Two inputs were revised with it: gifts follow the mid 2025 population (8.23 billion instead of 8.3 billion, D-BY-02), and the spend based factors use the 2025 CPI-U (deflator 0.9090 instead of 0.8795, D-BY-03). Every other input is unchanged. Compared with the 2026 draft, Scope 1 is 0.8% lower (fewer gifts), Scope 3 is 1.0% higher (the higher deflator raises categories 1 to 6 by about 2.5%) and the gross total is 0.4% higher.

# Things only Santa's inventory can teach

- **Letters are not orders.** Children's letters create no purchase obligation, so the gifts people buy each other stay outside the boundary.
- **The most efficient data center on Earth runs on coal.** Free polar cooling gives a PUE of 1.1, and every kWh still comes from a 33% efficient coal plant.
- **Sprinklers freeze at the Pole.** So the data halls use a fluorinated gas whose leaks (81,000 t) outweigh the entire reindeer herd 17,000 times.
- **Five percent of the freight, half the fleet emissions.** Electronics fly; everything else sails.
- **Santa's coal never leaves the North Pole.**
- **Reindeer are the smallest line in Scope 1.** The herd emits 4.65 t a year and eats 14.6 t of feed costing USD 3,650. One check of the Naughty or Nice list for a town of 30,000 people emits more.
- **Elves eat 2.1 Mt CO₂e a year**, and 0.43 Mt of it is candy.

# References

1. World Resources Institute and WBCSD, The Greenhouse Gas Protocol: A Corporate Accounting and Reporting Standard, revised edition, 2004.
2. World Resources Institute and WBCSD, GHG Protocol Scope 2 Guidance, 2015.
3. World Resources Institute and WBCSD, Corporate Value Chain (Scope 3) Accounting and Reporting Standard, 2011.
4. World Resources Institute and WBCSD, Technical Guidance for Calculating Scope 3 Emissions, 2013.
5. US EPA Center for Corporate Climate Leadership, Simplified GHG Emissions Calculator, September 2024.
6. IPCC, Fifth Assessment Report (AR5), Working Group I, 2013.
7. IPCC, 2006 Guidelines for National Greenhouse Gas Inventories, Volume 2, Chapter 4 (fugitive emissions from coal mining).
8. IPCC, 2006 Guidelines for National Greenhouse Gas Inventories, Volume 4, Chapter 10 (livestock).
9. IPCC Emission Factor Database, enteric fermentation of reindeer (Finland national inventory).
10. US EPA, Supply Chain Greenhouse Gas Emission Factors v1.3 by NAICS-6, 2024. https://doi.org/10.23719/1531143
11. US Bureau of Labor Statistics, Consumer Price Index for All Urban Consumers (CPI-U), U.S. city average, all items, annual averages 2022 (292.655) and 2025 (321.943). https://www.bls.gov/regions/northeast/data/consumerpriceindex_us_table.htm
12. United Nations, World Population Prospects 2024, medium variant, mid 2025, via Our World in Data.
13. Ember, Yearly Electricity Data, via Our World in Data.
14. World Bank, What a Waste 3.0 Global Database, version 4, 2026.
15. NFPA 2001, Standard on Clean Agent Fire Extinguishing Systems.
16. IEC 62271-1, High-voltage switchgear and controlgear, Part 1: Common specifications.
