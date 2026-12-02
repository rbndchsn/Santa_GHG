---
title: Santa Claus Enterprises Greenhouse Gas Inventory Management Plan
subtitle: Corporate GHG inventory, base year 2025
author: Robin Duchesneau
date: 2026-12-02
version: 5.1
status: draft for the 2025 base year cycle
source_files: Santa_GHG_IMP_v2.md, brainstorming.md, planning_v4.md, SCE_MSI_Calculator_EPAExtended_v15.xlsm, registers/, country_data_V2/
---

# Version information

| Item | Value |
|---|---|
| IMP version | 5.1 |
| Date | 2026-12-02 |
| Scope of this plan | Corporate GHG inventory of Santa Claus Enterprises and its subsidiaries North_Pole_1 LLC to North_Pole_8 LLC |
| Structure | US EPA Inventory Management Plan guidance and checklist (1, 2) |
| Review | Updated at every inventory cycle and whenever boundaries, methods or data systems change |

# Organization information

| Item | Value |
|---|---|
| Organization | Santa Claus Enterprises (holding company) |
| Corporate address | The North Pole |
| Business | Design, manufacture and delivery of one gift per human each year; brand licensing |
| Inventory lead | Robin Duchesneau |
| Contact | github.com/rbndchsn/Santa_GHG |
| Reporting period | Calendar year (January 1 to December 31); first inventory: January 1 to December 31, 2025 |
| Base year | 2025, the first inventory |

# Boundary conditions

## Organizational boundary

### Approach

Santa Claus Enterprises uses the **operational control** approach of the GHG Protocol Corporate Standard (3). The group reports 100% of the emissions of every entity it operates, whatever its ownership share, and none of the emissions of entities it does not operate. Equity share results are prepared as a comparison and disclosed alongside the inventory.

Operational control is held where Santa Claus Enterprises has full authority to introduce and implement operating policies. This includes North_Pole_3 LLC, where the group owns 49% but operates the mine under an operating agreement, and North_Pole_4 LLC, a 50/50 joint venture that Santa staffs and powers.

**Leases:** cargo aircraft are leased from an external lessor and operated by North_Pole_6 LLC. Under operational control their emissions are Scope 1. The group leases out no assets.

### Facilities and entities

| Entity | Activity | Ownership | Partner | Operational control | Included |
|---|---|---|---|---|---|
| Santa Claus Enterprises | Holding company; legal, insurance, accounting | 100% | | Yes | 100% |
| North_Pole_1 LLC | Workshop, elf village, bakery | 100% | | Yes | 100% |
| North_Pole_2 LLC | Coal fired power station and geothermal plant | 60% | Mrs. Claus Family Trust (40%) | Yes | 100% |
| North_Pole_3 LLC | Underground coal mine | 49% | Krampus Holdings (51%) | Yes, under operating agreement | 100% |
| North_Pole_4 LLC | Data center (Naughty or Nice list) | 50% | Tooth Fairy Ventures (50%) | Yes | 100% |
| North_Pole_5 LLC | Polar Procurement: all purchasing; ships goods to an Arctic drop off port | 100% | | Yes | 100% |
| North_Pole_6 LLC | Fleet: icebreakers, leased cargo aircraft, the sleigh | 100% | | Yes | 100% |
| North_Pole_7 LLC | Reindeer ranch | 100% | | Yes | 100% |
| North_Pole_8 LLC | Licensing of the Santa brand to mall Santas | 100% | | Yes | 100%; licensees reported as franchises (Scope 3 category 14) |

All operations are at the North Pole, except the purchasing activities of North_Pole_5 LLC at the Arctic drop off port. The entity list is maintained in the SCE Entities sheet of the inventory workbook.

## Operational boundary

### Greenhouse gases

The inventory covers the seven gases of the GHG Protocol: CO₂, CH₄, N₂O, HFCs, PFCs, SF₆ and NF₃.

| Gas | Main sources |
|---|---|
| CO₂ | Coal and fuel combustion; supply chain |
| CH₄ | Coal mine; reindeer; combustion |
| N₂O | Combustion; reindeer manure |
| HFCs | HFC-227ea in the data center fire suppression systems (North_Pole_4) |
| SF₆ | Gas insulated switchgear at the power station (North_Pole_2) and the data center substation (North_Pole_4) |
| PFCs, NF₃ | Not expected: no aluminum smelting or semiconductor manufacturing |

### Source identification

Sources are identified each cycle with the EPA Boundary Questions for Scope 1 and Scope 2 and a screening of the 15 Scope 3 categories (4, 5). Answers and reasons are recorded in the SCE Boundary sheet. A new asset, entity or activity is added to the inventory through the SCE Entities and SCE Activity Data sheets.

| EPA boundary question | Answer | Reason |
|---|---|---|
| Stationary combustion | Yes | Coal power station, coal boilers, bakery ovens, wood fireplaces |
| Mobile sources | Yes | Icebreakers, leased cargo aircraft, snowmobiles, plows, mining equipment |
| Refrigeration and AC | No | Outside air provides all cooling |
| Fire suppression | Yes | HFC-227ea in the data center; CO₂ in the mine and power station |
| Purchased gases | No | None purchased |
| Electricity | Yes | All self generated (Scope 1); none purchased |
| Steam | No | None purchased |
| Market based instruments | No | No purchased electricity |
| Business travel | Yes | Elves fly commercial to visit suppliers |
| Employee commuting | No | Elves walk to work from the elf village beside the workshop; company vehicles are Scope 1 |
| Upstream transportation | Yes | Ocean freight, trucking and port handling from suppliers to the Arctic drop off port |
| Waste | Yes | Production scrap and elf village waste, shipped back and recycled or landfilled at the drop off port |
| Offsets | No | None purchased |

### Scope 1 direct sources

| Category | Sources |
|---|---|
| Stationary combustion | Coal power station (North_Pole_2); coal boilers heating the elf village and workshop, bakery ovens, wood fireplaces (North_Pole_1). Biogenic CO₂ from wood reported separately |
| Mobile combustion | Icebreakers (marine gas oil), leased cargo aircraft (jet fuel), snowmobiles, plows and mining equipment (diesel). The sleigh burns no fuel |
| Fugitive | Underground coal mine methane, mining and post mining (North_Pole_3); fire suppression gases (HFC-227ea, CO₂); SF₆ from electrical switchgear |
| Agriculture | Reindeer enteric fermentation and manure (North_Pole_7) |

### Scope 2 indirect sources

#### Group inventory

None. All electricity and heat used by the group are generated by North_Pole_2 LLC (coal and geothermal) and delivered to group entities over the group's own direct lines. The North Pole has no grid connection. Under the GHG Protocol Scope 2 Guidance (15), self generation is generation owned or operated by the entity that consumes the power; when generation and consumption sit within the same organizational boundary with no grid connection, no Scope 2 is reported and the generation emissions are reported in Scope 1 only. Location based and market based Scope 2 of the group are both zero.

The scope of an emission is set by the organizational boundary (operational control), not by contracts. Internal supply contracts between group entities do not create Scope 2 at group level.

#### Internal electricity supply

| Item | Policy |
|---|---|
| Supplier | North_Pole_2 LLC (power station and geothermal plant) |
| Consumers | North_Pole_1 LLC (workshop, elf village, bakery), North_Pole_4 LLC (data center), and other group entities |
| Delivery | Group owned direct lines; no grid |
| Contract form | Internal supply agreements at the **plant average mix**: every consumer receives the same mix of coal and geothermal electricity (about 64% coal and 36% geothermal, in line with the group's geothermal share) |
| Attribute allocation | None. Geothermal attributes are not assigned to any single entity |
| Energy attribute certificates | **None issued** for geothermal or coal output |
| Emission rate for entity level reporting | Plant average emission rate: North_Pole_2 LLC Scope 1 emissions from generation divided by electricity delivered (coal and geothermal), calculated each year in SCE Activity Data B34. 2025: 0.622 t CO₂e per MWh |

**Reason for the policy:** with every consumer at the plant average and no certificates, no group entity can claim a lower emission rate than the plant it shares, and no attribute can be claimed twice. The geothermal share remains a physical fact of the group's energy supply, not a tradeable claim.

#### When Scope 2 applies: electricity crossing an organizational boundary

Under the direct line rule of the Scope 2 Guidance (15), when electricity is transferred by direct line from one entity to another, the producer reports Scope 1 and the consumer reports Scope 2; if all output is consumed, the consumer's Scope 2 equals the producer's Scope 1 for that electricity, less transmission and distribution losses. This applies to Santa Claus Enterprises in three cases:

| Case | Treatment |
|---|---|
| Entity level reports (for example North_Pole_4 LLC reporting to its joint venture partner, Tooth Fairy Ventures) | Scope 2 at the plant average emission rate, under both the location based and market based methods |
| Equity share comparison (the group holds 60% of North_Pole_2 LLC) | 60% of plant emissions in Scope 1; electricity consumed from the 40% held by the Mrs. Claus Family Trust reported as Scope 2 at the plant average emission rate. Scope 1 plus Scope 2 is unchanged. The Scope 2 Guidance has no explicit rule for partially owned generation; this treatment applies the direct line rule |
| Any future change of operator of North_Pole_2 LLC | The group would report all consumed electricity as Scope 2 under a supply contract, and the plant's emissions would leave the group's Scope 1 |

#### Location based and market based methods off grid

- **Location based:** with no grid, no regional or national grid average applies. For a direct line without certificates, the Scope 2 Guidance uses the source specific emission factor of the direct line (15). For Santa Claus Enterprises: the plant average emission rate.
- **Market based:** the hierarchy of the Scope 2 Guidance ranks energy attribute certificates first, then contracts such as power purchase agreements, supplier specific emission rates, residual mix and other grid averages (15). With no certificates and no grid, the market based result equals the source specific rate conveyed by the supply contract. Both methods therefore give the same result.

#### Power purchase agreements and contractual claims

- **Contracts can convey attributes off grid:** where no tracking system issues certificates, a power purchase agreement can convey emission rate attributes if it explicitly confers them on the buyer; an audit trail or other mechanism must show that no other entity claims the same attributes (15).
- **Scope 2 Quality Criteria** (15) that any contractual claim must meet: convey the direct GHG emission rate attribute of the electricity produced; be the only instrument carrying that claim; be tracked and redeemed, retired or cancelled by or on behalf of the reporting entity; be issued and redeemed as close as possible to the period of consumption; be sourced from the same market as the consuming operations; be transferred to the reporting entity only. Without certificates, a third party should verify that the contract conveys a unique right to claim the emission rate.
- **Chain of custody:** the internal supply agreements and the annual plant average emission rate form the audit trail for any entity level or partner claim.
- **Allocation risk (prohibited by the internal supply policy):** an internal contract assigning all geothermal attributes to one entity (for example "the Naughty or Nice list runs on 100% geothermal") would leave the other consumers with a coal heavier residual. Group totals would not change, but entity claims would be selective. The Scope 2 Guidance requires unique claims and assigns the remaining power residual mix emissions, not the average rate (15).
- **Certificate risk:** if certificates were issued and sold for geothermal output, the group could no longer treat that geothermal electricity as zero emission in any market based claim; replacement certificates, supplier specific rates or residual mix factors would apply (15). Physical Scope 1 accounting would not change.

#### Standard revision

The 2015 Scope 2 Guidance remains in force. The Scope 2 revision (public consultation October 2025 to January 2026) proposes hourly matching and deliverability for the market based method; these are not final requirements, with a consolidated draft expected in 2027 and publication expected around 2028 (16). The group monitors the revision at each inventory cycle; with no grid connection and no purchased electricity, no change to the group inventory is expected.

### Scope 3 indirect sources

| Category | Status | Basis |
|---|---|---|
| 1 Purchased goods and services | Reported | Materials, components, wrapping, elf food, uniforms, reindeer feed, services |
| 2 Capital goods | Reported | Servers, mining machinery, construction, turbine overhaul, icebreaker |
| 3 Fuel and energy related | Reported | Upstream of purchased fuels (marine gas oil, jet fuel, diesel). Coal is produced by the group, so its upstream emissions (mining methane, mining equipment) are already in Scope 1 and do not appear in category 3 |
| 4 Upstream transportation | Reported | Ocean freight, trucking and port handling from suppliers to the drop off port. Air transport happens only on the last leg to the Pole, in the group's leased aircraft (Scope 1) |
| 5 Waste in operations | Reported | Production scrap (half recycled, half landfilled) and elf village waste (landfilled), shipped back on returning icebreakers to the drop off port |
| 6 Business travel | Reported | Elf supplier visits |
| 7 Employee commuting | Zero | Elves live in the elf village beside the workshop and walk to work; there are no private cars or public transit at the Pole; snowmobiles and plows are company vehicles, in Scope 1 |
| 8 Upstream leased assets | Not applicable | The only leased assets, the cargo aircraft, are operated by North_Pole_6, so their fuel is Scope 1 under operational control (Corporate Standard, appendix F) |
| 9 Downstream transportation | Not applicable | Gifts go straight from the Pole to homes in Santa's own sleigh; no carrier, warehouse or retailer outside the group handles them after they leave |
| 10 Processing of sold products | Not applicable | Gifts leave the workshop finished and wrapped; nobody processes them further |
| 11 Use of products | Reported | As producer of the gifts, the group reports the use phase of gifts that use power, by country |
| 12 End of life of products | Reported | Gifts, packaging and wrapping, by country |
| 13 Downstream leased assets | Not applicable | The group leases no assets to others; brand licences to mall Santas are franchises (category 14) |
| 14 Franchises | Reported | Mall Santas licensed by North_Pole_8 LLC |
| 15 Investments | Not relevant | The group holds no investments outside its own companies; partly owned companies are consolidated under operational control and shown in the equity share and financial control comparisons |

**Coal never leaves the group:** every tonne mined by North_Pole_3 LLC is burned in group operations.

Gifts that people buy for each other are outside the boundary. Children's letters are not orders. Cookies, milk and carrots left by households are gifts: households alone decide whether and what to leave, and Santa does not order, choose or pay for them. With no control or influence over them, the group excludes them from the boundary and discloses them for transparency (judgment call J08).

### Renewable energy certificates and offsets

The group purchases no electricity and holds no renewable energy certificates or power purchase agreements. The group purchases no offsets. Offsets, if purchased in future, will be reported separately and never deducted from gross emissions.

# Emissions quantification

## Methods

| Source | Method | References |
|---|---|---|
| Coal combustion | Coal energy is derived from energy demand: workshop electricity (kWh per kg of material processed x gift mass x gifts), data center load (per person checked, two checks a year, with power usage effectiveness), and heat demand per elf; divided by power station and boiler efficiencies; reduced by the geothermal share (36%). Entered as bituminous coal (MMBtu) in the EPA calculator as two sources linked to the activity data: NP2-PS (power station, North_Pole_2 LLC) and NP1-BLR (heating boilers for the elf village, workshop, bakery and warehouses, North_Pole_1 LLC) | (6) |
| Mobile combustion | Fleet fuel derived from freight demand: freight from the Arctic drop off port to the Pole (gift materials, production scrap, elf food, diesel, supplies) x distance x fuel intensity, split between icebreakers and cargo aircraft; ground equipment diesel from the shipped diesel. Fuel volumes (gallons) entered in EPA Mobile Sources as NP6-ICE, NP6-AIR, NP3-MIN and NP1-SNW, linked to the SCE Fleet sheet. Fuel purchases in the accounts payable ledger are reconciled to these volumes | (6) |
| Coal mine methane | IPCC Tier 1, underground mine: coal mined (from the coal mass balance) multiplied by mining and post mining factors | (7) |
| Reindeer | IPCC Tier 1: herd size multiplied by enteric fermentation and manure CH₄ factors, plus manure N₂O from nitrogen excretion (stabled, solid storage); footprint shown per named reindeer | (8, 17) |
| Fire suppression | EPA Fire Suppression Option 2 (simplified material balance): annual recharge of existing systems, estimated as installed quantity x the EPA leak rate for fixed systems (3.5%). Installed HFC-227ea from the data hall volume (IT load / power density x ceiling height) x design quantity | (6, 18) |
| SF₆ | Nameplate capacity x annual leak rate x GWP; supplemental line, because the EPA calculator has no electrical equipment sheet | (13, 19) |
| Wood fireplaces | EPA Stationary Combustion, wood and wood residuals (short tons): CH₄ and N₂O in Scope 1; biogenic CO₂ reported separately | (6) |
| Scope 3 categories 1 to 6, common method | Spend based: invoice value in 2025 USD x CPI-U deflator 0.9090 (2022 average 292.655 / 2025 average 321.943) x the EPA supply chain factor with margins (kg CO₂e per 2022 USD) for the purchase's NAICS code. Purchases are mapped to the material bought, never to toy manufacturing, so the group's own manufacturing emissions are not counted twice. Each purchase line starts from a physical requirement in SCE Procurement (quantity x delivered price), is invoiced in the SCE AP Ledger (171 fictional invoices of North_Pole_5 LLC, dated in 2025, all in USD) and reconciled line by line with zero tolerance | (9, 14) |
| Scope 3 category 1, purchased goods and services | 26 purchase lines, 124 invoices. Gift materials from the material mix x 0.8 kg product mass x gifts, plus 5% production scrap: woven fabrics (NAICS 313210, 0.507 kg per 2022 USD), plastics resin (325211, 1.045), sawn lumber (321113, 0.264), paper (322121, 0.649), steel (331110, 0.787), paints (325510, 0.291), rechargeable batteries (335911, 0.337), semiconductors (334413, 0.215), printed circuit assemblies (334418, 0.101). Packaging and wrapping from 0.25 kg and 0.1 kg per gift: folding paperboard boxes (322212, 0.479), wrapping paper, ribbon and tags (322299, 0.343). Elf food at 0.4 t per elf (bakery 311812, milk 311511, vegetables 111219, prepared meals 311991, confectionery 311340); two uniforms per elf (315210); reindeer hay (111940); firewood (113310); fire suppression agent and SF₆ refills (325120). Services at fixed annual amounts: machinery maintenance (811310), software development (541511), backup hosting (518210), insurance (524126), legal (541110), accounting (541211) | (9) |
| Scope 3 category 2, capital goods | 5 purchase lines, 7 invoices, reported in full in the year of purchase (no depreciation): servers for the data center (0.5 kW per server, five year replacement cycle: 187,900 servers at USD 8,000; NAICS 334111), elf housing renovation (236118), icebreaker progress payment (336611), mining machinery (333131), turbine generator overhaul (333611) | (9) |
| Scope 3 category 3, fuel and energy related activities | 4 purchase lines, 16 invoices: upstream (well to tank) emissions of the purchased fuels, with fuel volumes taken from the fleet model and reconciled to the EPA Mobile Sources entries: jet fuel, marine gas oil and diesel for mining equipment and for snowplows and snowmobiles, all at the petroleum refineries factor (324110, 0.27). Coal is produced by the group, so its upstream emissions (mine methane, mining equipment) are already in Scope 1. No purchased electricity, so no transmission and distribution losses | (9) |
| Scope 3 category 4, upstream transportation and distribution | 3 purchase lines, 16 invoices: all inbound freight tonnage except fuels (11.88 Mt) priced per tonne for trucking from suppliers to ports of loading (484121), ocean freight to the Arctic drop off port (483111) and port handling and transshipment (488310). The last leg from the port to the Pole is in the group's own icebreakers and leased aircraft (Scope 1) | (9) |
| Scope 3 category 5, waste generated in operations | 3 purchase lines, 6 invoices, priced per tonne treated: production scrap (5% of gift materials), half recycled at a materials recovery facility (562920) and half landfilled (562212); elf village waste at 0.25 t per elf, landfilled (562212). Waste is shipped back on returning icebreakers to the drop off port. Coal ash is backfilled into the group's own mine (no category 5 line) | (9) |
| Scope 3 category 6, business travel | 2 purchase lines, 2 invoices: commercial airfare (481111) and hotels (721110) for elf supplier visits, at fixed annual amounts. The EPA Business Travel sheet is left empty to avoid double counting | (9) |
| Scope 3 category 11 | By country: gifts (one per human, allocated by population) x share of gifts that use power (20%) x annual electricity use (4 kWh) x lifetime (3 years) x the country's grid emission factor (lifecycle). Direct use phase emissions over the product lifetime, reported in the year the gifts are delivered | (4, 10, 11) |
| Scope 3 category 12 | By country: mass of gifts, packaging and wrapping by material x the country's treatment mix (grouped into landfill and other, combustion, recycling) x EPA WARM based treatment factors. Composting and digestion shares and factors marked NA use the landfilled factor; textiles use the EPA carpet factor as a synthetic fibre proxy; countries without waste data use the population weighted world mix | (6, 12) |
| Scope 3 category 14 | Average data: licensed mall Santas x electricity per grotto (lighting and display load over the season plus a seasonal share of mall energy for the grotto floor area) x United States grid factor | (5, 11) |

Calculations are performed in the EPA Simplified GHG Emissions Calculator, extended with group sheets for sources the calculator does not cover (SCE Mod Log lists every addition).

**Where each source is calculated**

| Source | Calculated in | Note |
|---|---|---|
| Stationary combustion | EPA Stationary Combustion (NP2-PS, NP1-BLR, NP1-WOOD) | Quantities linked to SCE Activity Data |
| Mobile combustion | EPA Mobile Sources (NP6-ICE, NP6-AIR, NP3-MIN, NP1-SNW) | Fuel volumes linked to SCE Fleet |
| Fire suppression | EPA Fire Suppression, Option 2 (rows 48 and 52) | Recharge quantities linked to SCE Fire and SF6. Table 3 (screening) is not used: its results in lb are added to the metric ton total without conversion (cell F115), which overstates emissions 2.2 times |
| SF₆ | SCE Fire and SF6 | Not covered by the EPA calculator |
| Coal mine methane, reindeer | SCE Coal Mine Methane, SCE Reindeer | Not covered by the EPA calculator |
| Scope 3 categories 1 to 6 | SCE AP Ledger, totalled in SCE Scope 3 Supplement | Spend based; reconciled to SCE Procurement |
| Scope 3 categories 11 and 12 | SCE Countries (236 countries) | Country level models |
| Scope 3 category 14 | SCE Franchises | Average data |
| Equity share and financial control comparisons | SCE Consolidated Summary, rows 26 to 44 | Disclosed for comparison |
| Emissions by gas | SCE Gas Breakdown | Seven gases, from the EPA calculation rows; reported each year (Corporate Standard, chapter 9) |
| Inventory by legal entity | SCE Entity View | Scope 1 by source, Scope 3 by receiving entity |
| Uncertainty | SCE Uncertainty | Ranges by line from registers/SCE_MSI_Register_Uncertainty_v1.csv, combined by error propagation |
| Intensity metrics | SCE Consolidated Summary, rows 46 to 55 | Per gift, per elf, per MWh, per person checked, per tonne of freight, per USD |

**EPA Scope 3 sheets intentionally empty:** the EPA Boundary Questions answer Yes for business travel, upstream transportation and waste, but the EPA Business Travel, Upstream Trans and Dist, and Waste sheets are left empty on purpose. These categories (6, 4 and 5) are calculated spend based in the SCE AP Ledger, and entering them in both places would double count. Each of the three EPA sheets carries a note in cell A4 saying so (SCE Mod Log M20). As a result, the EPA Summary shows zero for these Scope 3 lines (G72 to G75); the group totals come from the SCE Consolidated Summary. When activity data become available (tonne miles or distances for freight, distances for travel, tonnage and treatment for waste), these categories move to the EPA sheets, because activity based data are preferred over spend; the change is recorded as a methodology change under the base year recalculation policy.

## Emission factors and constants

| Factor | Value | Reference |
|---|---|---|
| Bituminous coal | 93.28 kg CO₂, 11 g CH₄, 1.6 g N₂O per mmBtu; 24.93 mmBtu per short ton | (6) |
| Global warming potentials | IPCC AR5, 100 year (CH₄ 28, N₂O 265) | (6, 13) |
| Underground mining CH₄ | 18 m³ per tonne mined; post mining 2.5 m³ per tonne; density 0.00067 t/m³ | (7) |
| Reindeer | Enteric CH₄ 19.9 kg per head per year (Finland national inventory factor for reindeer, IPCC Emission Factor Database); manure CH₄ 0.22 kg per head per year (IPCC deer default, no reindeer default); manure N₂O: 0.23 kg N per 1,000 kg live weight per day (IPCC, reindeer), 100 kg live weight, 0.005 kg N₂O-N per kg N (solid storage) | (8, 17) |
| Spend based factors | 1,016 commodities, kg CO₂e per 2022 USD, purchaser price, with margins | (9) |
| Price deflator | CPI-U 2022 annual average (292.655) divided by CPI-U 2025 annual average (321.943): 0.9090. Ledger amounts are in 2025 USD; the EPA factors are in 2022 USD | (14) |
| Grid emission factors | Lifecycle g CO₂e/kWh by country, latest available year; world average for countries without data and for values of zero, which are not valid (Central African Republic) | (11) |
| Waste treatment mix | Share of municipal solid waste by treatment route, by country | (12) |
| Fire suppression | HFC-227ea GWP 3,350, CO₂ 1; design quantity 0.55 kg per m³ (7% at 20°C); recharge 3.5% a year | (6, 18) |
| SF₆ | GWP 23,500; leak rate 1% a year (standard rate for older equipment) | (13, 19) |
| Waste treatment factors | EPA WARM based factors in the EPA calculator (t CO₂e per short ton): mixed plastics, dimensional lumber, carpet, mixed paper, mixed electronics, mixed metals, corrugated containers | (6) |
| Foreign exchange | Not needed: all supplier invoices are in USD | |

Factors are reviewed at each inventory cycle against the latest releases of the sources above. Changes are recorded in the SCE Mod Log and assessed under the base year recalculation policy.

# Data management

## Activity data

| Activity data | Source in the group | Owner |
|---|---|---|
| Gifts produced | One per human; world population (UN World Population Prospects) | North_Pole_1 LLC |
| Elves (headcount) | Derived from production: one gift per elf hour, 2,000 hours a year | North_Pole_1 LLC |
| Heat demand | 3 MWh per elf per year (homes and workshop share) plus warehouse heat (about 14.8 km² x 100 kWh per m²); heating by separate coal boilers | North_Pole_1 LLC |
| Gift mass | 1.15 kg per gift: product 0.8 kg, packaging 0.25 kg, wrapping 0.1 kg. Used for workshop electricity, the purchase quantity check, end of life (category 12) and Extended Producer Responsibility reporting | North_Pole_1 LLC |
| Workshop electricity | 1.5 kWh per kg of product x 0.8 kg x gifts | North_Pole_1 LLC |
| Data center load | 0.25 kWh per person per check, two checks, power usage effectiveness 1.1 | North_Pole_4 LLC |
| Power station and boiler efficiencies | 33% and 80%, higher heating value basis (consistent with EPA coal factors); plant records in later cycles | North_Pole_2 LLC |
| Geothermal share | 36% of energy demand | North_Pole_2 LLC |
| Coal mined | Coal mass balance: burned + stockpile change | North_Pole_3 LLC |
| Fuel volumes | Derived from freight demand (SCE Fleet); fuel invoices reconciled to these volumes | North_Pole_6 LLC, through Polar Procurement |
| Reindeer herd | Herd register: eight named reindeer | North_Pole_7 LLC |
| Purchases | Accounts payable ledger: invoice, supplier, description, quantity, amount, currency, NAICS code, Scope 3 category | North_Pole_5 LLC (Polar Procurement) |
| Population, grid factors, waste treatment by country | Published datasets (UN, Ember, World Bank) | Inventory lead |
| Licensed mall Santas | Licensing register: 20,000 licensees | North_Pole_8 LLC |
| Fire suppression and switchgear | Installed agent and SF₆ quantities, recharge records | North_Pole_2, North_Pole_3, North_Pole_4 |
| Firewood | Purchases of Yule logs: 0.1 short ton per elf dwelling | North_Pole_1 LLC |

In the base year, coal consumption is estimated from energy demand. Metered coal consumption at the power station and boilers is the preferred source in later cycles.

## Data process

1. Each entity provides its activity data once a year for the calendar year.
2. Every decision is first written in a decision register (registers folder): input values with status and data quality, every cell entered in an EPA sheet, and the status of every EPA data entry sheet. The inventory workbook is built from the registers; no value is typed into it by hand. The build stops if a register line cannot be applied or an input has no register line.
3. Activity data feed the EPA calculator sheets and the group's supplemental sheets; the accounts payable ledger feeds Scope 3 categories 1 to 6; country data feed categories 11 and 12.
4. The SCE Consolidated Summary combines all lines into the group total, gross, with no offsets deducted.
5. Completeness checks count placeholders, unreconciled procurement lines and failed internal checks; the inventory is final only when all are zero. Decisions awaiting the inventory lead's review are counted separately.
6. Final results are exported for publication.

**Intensity metrics:** to be determined.

## Quality assurance

- Each change is checked against an independent calculation. Session 2.2 check: EPA stationary combustion 12,228,998 t CO₂e against an independent calculation of 12,231,332 t (difference 0.02%, from EPA's per short ton coal factor of 2,325 kg versus 93.28 kg per mmBtu x 24.93 mmBtu per short ton); coal mine methane and plant average emission rate matched exactly. Warehouse heating check (workbook v8): stationary combustion 12,612,324 t CO₂e and mine methane 1,877,824 t CO₂e, both matched exactly. Reindeer check (workbook v11): 0.581 t CO₂e per reindeer, 4.65 t for the herd, matched exactly. Fleet check (workbook v10): EPA mobile combustion 1,482,891 t CO₂e against an independent calculation of about 1,482,900 t (diesel 75.06 million gallons x 10.21 kg CO₂, jet fuel 71.22 million gallons x 9.75 kg CO₂, plus CH₄ and N₂O).
- Sessions 2.6 to 2.10 check (workbook v12): fire suppression 81,471 t CO₂e from the EPA sheet against 81,468 t (HFC-227ea) + 2.45 t (CO₂) by hand; SF₆ 1,410 t exact; wood CH₄ and N₂O about 1,050 t against 1,049 t; categories 1 to 6 recomputed independently from the 171 ledger lines and the EPA factor file, exact; category 12 world check 0.741 x 0.530 + 0.189 x 1.076 + 0.070 x 0.151 = 0.607 kg per gift against 0.606; category 14 3,826 kWh per grotto x 384.4 g = 1.47 t, exact; equity share Scope 1 and Scope 2 recomputed by hand, exact. No formula errors in any sheet.
- Every workbook build is fully recalculated (scripts/recalc_libreoffice.py) before results are read, because cached values in the EPA sheets are otherwise not refreshed outside Excel.
- External datasets are stored with a SHA-256 checksum, verified after every transfer.
- After every workbook build: scan for formula errors and confirmation that the EPA calculator's own sheets, formulas, macros and validation lists are unchanged.
- Reporting year change check (workbook v15, 2026-12-02): the full chain was rebuilt from the registers with 2025 inputs; the independent validation script passed 62 of 62 checks (Scope 1 15,923,649 t, Scope 3 31,699,490 t, gross 47,623,139 t CO₂e); no formula errors; the only EPA sheet changed is Summary (reporting period cells from the register).
- **Main uncertainties:** spend based factors (US averages applied to non US suppliers), coal estimated from demand rather than metered, deer factor used for reindeer, lifecycle rather than combustion only grid factors, gaps in country waste data (11.4% of population gap filled), category 11 use assumptions, fictional prices in the accounts payable ledger.

## Data system security

- The EPA calculator is kept unmodified as the reference. The group workbook is rebuilt from it by script, so every version can be reproduced.
- Earlier versions of all files are kept.
- Published files exclude third party tools whose licenses do not allow distribution.

## Integrated tools

EPA Simplified GHG Emissions Calculator extended with group sheets; EPA Supply Chain GHG Emission Factors; build scripts; published results on a public web page.

## Publication and independent validation

1. The fully recalculated workbook is exported to data files (scripts/export_data.py): data/inventory.json and CSV tables for Scope 1, Scope 3, countries, the accounts payable ledger and the herd.
2. An independent validation script (scripts/validate_inventory.py) recomputes every Scope 1 line, every Scope 3 category and all 236 countries from the registers and the source datasets, without the workbook, using emission factors re-keyed from their published sources. It also checks totals, the equity share comparison, the absence of placeholders and the publication gate. Base year result: 60 checks, all passing. Tolerances are 0.01% to 0.1%, except mobile combustion (2.5%, CO₂ only against CO₂e).
3. The public web page (docs/index.html) is generated from the data files only (scripts/build_site.py); the build stops if any validation check fails.
4. Repository: github.com/rbndchsn/Santa_GHG, published with GitHub Pages. A workflow reruns the validation on every change. Third party tools whose licenses do not allow distribution are excluded.

## Frequency

Annual, calendar year.

# Assumptions

Assumptions used in the 2025 base year inventory. Each was agreed by the inventory lead on the date shown. A change to any assumption is a methodology change and is assessed under the base year recalculation policy.

## Production and workforce

| Assumption | Value | Basis | Agreed |
|---|---|---|---|
| Gifts produced | One gift per human: about 8.23 billion | World population, mid 2025: 8,231,613,067 (UN World Population Prospects 2024, medium variant) (10) | 2026-12-01; revised to the 2025 population 2026-12-02 |
| Gift mass | 1.15 kg per gift: product 0.8 kg, packaging 0.25 kg, wrapping 0.1 kg | Gift basket for all ages; about 9.5 million tonnes a year (9.46 Mt) | 2026-12-02 |
| Elf productivity | 1 gift per elf hour, 2,000 working hours a year | Handcrafted production with coal powered machinery; about 4.12 million elves (4,115,000) | 2026-12-02 |

## Product material mix

Share of the 0.8 kg product mass. Used for the purchase quantity check, end of life treatment (category 12) and Extended Producer Responsibility reporting.

| Material | Share of product mass | kg per gift | Typical gifts |
|---|---|---|---|
| Plastics | 30% | 0.24 | Toys, figures, building bricks, games |
| Wood | 20% | 0.16 | Wooden toys, puzzles, sleds |
| Textiles | 20% | 0.16 | Clothing, plush toys, scarves |
| Paper | 15% | 0.12 | Books, board games, cards |
| Electronics and batteries | 10% | 0.08 | Electronic toys, devices, chargers |
| Metal | 3% | 0.024 | Bikes and tools (small share), parts |
| Paint and coatings | 2% | 0.016 | Finishes on toys |
| **Total** | **100%** | **0.8** | |

Agreed 2026-12-02. The electronics mass share is distinct from the share of gifts that use power (category 11), which is set separately.

## Energy

| Assumption | Value | Basis | Agreed |
|---|---|---|---|
| Heat demand | 3 MWh per elf per year | About 8 elves per attached dwelling (24 MWh per dwelling) plus workshop share; below a detached house in interior Alaska (about 40 MWh) | 2026-12-02 |
| Warehouse heating | Separate heat demand line: floor area sized for the pre Christmas peak (8.23 billion packaged gifts x 0.009 m³, racks 10 m high, 50% usable floor: about 14.8 km²) x 100 kWh per m² per year (frost protection at +5°C): about 1.48 TWh, supplied by the coal boilers | Batteries, electronics, paints and glued wood cannot be stored for months at about -30°C; room temperature would waste coal. Heat intensity from about 0.5 W per m² of floor per K and about 8,400 degree days | 2026-12-02 |
| Freight to the Pole | About 11.95 million tonnes a year: gift materials 9.46 Mt, production scrap 5% (0.47 Mt), elf food 0.4 t per elf (1.65 Mt), ground diesel 0.07 Mt, other supplies 0.30 Mt. Coal is not freight | Mass balance of what the Pole consumes | 2026-12-02 |
| Transport modes and distances | Icebreaker convoy 1,500 km for all freight except electronics and batteries (11.30 Mt); cargo aircraft 1,300 km for electronics and batteries (0.66 Mt) | Northernmost Arctic ports; high value, time sensitive goods by air | 2026-12-02 |
| Fuel intensities | Icebreakers 10 g marine gas oil per tonne km; aircraft 0.25 kg jet fuel per tonne km; both round trip with empty return | Ice class cargo about two to three times open water ships; cargo aircraft about 0.15 to 0.17 kg per laden tonne km plus empty return | 2026-12-02 |
| Ground equipment | 70,000 t of diesel: 30% mining equipment, 70% snowplows and snowmobiles | Diesel shipped equals diesel used | 2026-12-02 |
| Fuel densities | Marine gas oil 3.22, jet fuel 3.03, diesel 3.18 kg per gallon | Typical published values | 2026-12-02 |
| Reindeer herd | Eight reindeer: Dasher, Dancer, Prancer, Vixen, Comet, Cupid, Donder, Blitzen (A Visit from St. Nicholas, 1823); no breeding stock in the base year; average live weight 100 kg | The traditional team; base year covers the working herd only | 2026-12-02 |
| Heating system | Separate coal fired boilers for the elf village and workshop; no combined heat and power in 2025 | Existing equipment; combined heat and power remains a future reduction option outside the base year | 2026-12-02 |
| Power station efficiency | 33% | Older subcritical coal plant, higher heating value basis consistent with the EPA coal factors | 2026-12-02 |
| Boiler efficiency | 80% | Older coal boilers, higher heating value basis | 2026-12-02 |
| Geothermal share | 36% of energy demand | Group geothermal plant at North_Pole_2 LLC | 2026-12-01 |
| Workshop electricity | 1.5 kWh per kg of product (0.8 kg per gift) x gifts: about 9.9 TWh a year | Blend of plastic molding (about 1 to 3 kWh per kg on older machines) with lower intensity wood, textile and paper processing, plus lighting and ventilation through the polar night. Packaging and wrapping arrive finished and gifts are wrapped by hand: no workshop electricity applied to them | 2026-12-02 |
| Data center checks | Two checks per person per year | Making a list, checking it twice | 2026-12-01 |
| Data center load | 0.25 kWh of IT energy per person per check; power usage effectiveness 1.1: about 4.5 TWh a year | Free polar cooling; about 1% of world data center electricity use | 2026-12-02 |
| Coal mine methane factors | Mining 18 m³ CH₄ per tonne, post mining 2.5 m³ per tonne (IPCC Tier 1 underground average) | Mine depth unknown (secret location); average is the IPCC default when depth is not known | 2026-12-02 |
| Coal use and mass balance | All coal mined by North_Pole_3 LLC is burned in group operations (power station, boilers for production, warehouses and the elf village). Coal mined = coal burned + change in stockpile; in 2025 the stockpile change is zero. No coal ever leaves the group | 2026-12-02 (revised by the inventory lead) |
| Coal mine methane recovery | None in 2025: no capture, flaring or utilization. All mine methane is released and reported | A flare or gas plant at a secret location would be visible; capture is kept as a future reduction | 2026-12-02 |
| Internal electricity supply | Plant average mix (about 64% coal, 36% geothermal) for every consumer; no allocation of geothermal attributes; no certificates issued | See Scope 2 section | 2026-12-02 |

## Fugitive gases and fireplaces

| Assumption | Value | Basis | Agreed |
|---|---|---|---|
| Data center fire suppression | HFC-227ea total flooding of all data halls: 1.5 kW of IT load per m², 4 m ceilings, 0.55 kg per m³: about 689 t installed | Sprinklers are not used: pipes crossing unheated corridors freeze | 2026-12-02, pending lead review |
| Mine and power station fire suppression | CO₂ systems, 50 t in the mine and 20 t in the turbine enclosures | Usual practice for conveyors, substations and turbines | 2026-12-02, pending lead review |
| SF₆ | 5 t in power station switchgear, 1 t at the data center substation; 1% leak a year | Older equipment class | 2026-12-02, pending lead review |
| Fireplaces | 0.1 short ton of firewood per eight elf dwelling a year (Yule logs); no heat credit against coal | Ambiance during the Christmas season | 2026-12-02, pending lead review |

## Procurement

| Assumption | Value | Agreed |
|---|---|---|
| Electronics split | Batteries 40%, printed circuit assemblies 50%, semiconductors 10% of electronics mass | 2026-12-02, pending lead review |
| Elf food | 0.4 t per elf: bakery 25%, dairy 25%, vegetables 20%, prepared meals 20%, confectionery 10% | 2026-12-02, pending lead review |
| Uniforms and feed | Two uniforms per elf a year; 5 kg of hay and pellets per reindeer a day | 2026-12-02, pending lead review |
| Servers | 0.5 kW per server, replaced every five years | 2026-12-02, pending lead review |
| Prices | Delivered prices in 2025 USD per tonne, gallon or unit, and fixed amounts for services and capital projects (SCE Procurement) | 2026-12-02, pending lead review |
| Waste in operations | Production scrap half recycled, half landfilled; elf village waste 0.25 t per elf, landfilled | 2026-12-02, pending lead review |
| Invoicing | All suppliers invoice in USD | 2026-12-02, pending lead review |

## Boundary and reporting

| Assumption | Value | Agreed |
|---|---|---|
| Consolidation approach | Operational control; equity share disclosed as comparison | 2026-12-02 |
| Gifts purchased by humans | Outside the boundary; children's letters are not orders | 2026-12-01 |
| Use and end of life of gifts | Reported in Scope 3 categories 11 and 12 as producer of the gifts, by country | 2026-12-02 |
| Reporting by country | Gifts per country equal population; no individual level data | 2026-12-02 |
| Scope 3 method default | Spend based (EPA Supply Chain GHG Emission Factors v1.3), deflated from 2025 to 2022 USD with CPI-U | 2026-12-01; reporting year 2025 from 2026-12-02 |
| Purchases mapping | Each purchase mapped to the NAICS code of the material bought, never to toy manufacturing | 2026-12-02 |
| Global warming potentials | IPCC AR5, 100 year | 2026-12-01 |
| Coal ash | Backfilled into worked out sections of the group's own mine: owned disposal of inert material, no category 5 line and no material Scope 1 emissions | 2026-12-02, pending lead review |
| Scope 2 | Zero under operational control: no purchased electricity, heat or steam anywhere in the group, including at the drop off port | 2026-12-02, pending lead review |
| Category 11 parameters | 20% of gifts use electricity, 4 kWh a year each, three year life; lifecycle grid factors (conservative) | 2026-12-02, pending lead review |
| Category 12 rules | Treatment groups, NA factor substitution, textile proxy and world mix gap fill as described in Methods | 2026-12-02, pending lead review |
| Category 14 parameters | 20,000 licensees; 5 kW for 10 hours over 42 days; 50 m² at 300 kWh per m² a year; United States grid | 2026-12-02, pending lead review |

# Base year

- **Base year:** calendar year 2025, fixed. First year with an inventory, and the most recent complete year: 2026, including its Christmas Eve, is not complete at publication (decision D-BY-01, 2026-12-02).
- **Recalculation threshold:** 5% of base year emissions, individually or cumulatively.
- **Structural changes:** acquisitions, divestments, outsourcing or insourcing of emitting activities (for example a change in the group's stake in North_Pole_3 LLC or North_Pole_4 LLC). Applied to increases and decreases alike. Organic growth (more humans, more gifts) does not trigger recalculation.
- **Methodology changes and errors:** changes in methods, emission factors, global warming potentials, or correction of significant errors.
- **Improvements already in place in 2025** (the geothermal plant) are part of the base year and cannot be claimed as future reductions. Combined heat and power, not installed in 2025, remains available as a future reduction.
- **Coal mine methane capture:** Santa Claus Enterprises intends to capture the methane from its underground mine (North_Pole_3 LLC), by flaring or by using it as fuel in the power station, when conditions allow, in particular when it can be done without revealing the mine's location. No capture takes place in 2025, so the full mine methane is in the base year. Once implemented, capture is an operational change: it reduces reported emissions against the base year and does not trigger a base year recalculation.

# Management tools

## Roles and responsibilities

| Role | Responsibility |
|---|---|
| Santa Claus, chief executive | Approves the inventory and any climate target |
| Inventory lead (Robin Duchesneau) | Boundaries, methods, factor selection, consolidation, documentation, this IMP |
| Entity data owners (North_Pole_1 to North_Pole_8) | Provide and confirm their activity data |
| Polar Procurement (North_Pole_5 LLC) | Accounts payable ledger, NAICS mapping, supplier data |
| Independent reviewer | Reviews the inventory before publication; to be appointed |

## Training

To be determined.

## Document retention and control

- Every document carries its version, date and status; file names follow [Source]_[Domain]_[ContentType]_[Descriptor]_v[N].
- The SCE Mod Log records every addition to the EPA calculator; decisions are recorded with their date.
- Retention period: to be determined.

# Auditing and verification

- **Internal review:** full review of the inventory before publication.
- **External verification:** the group seeks third party assurance of the 2025 base year. Provider, standard and level of assurance to be determined.
- **Management review:** approval by Santa Claus before publication.
- **Corrective action:** findings are recorded with owner, due date and status.

| ID | Finding | Action | Status |
|---|---|---|---|
| CA01 | Use phase and end of life of gifts treated inconsistently | Both reported, as producer of the gifts | Closed |
| CA02 | Plant and boiler efficiencies not on the same energy basis as the EPA coal factors | Set to 33% and 80% on a higher heating value basis | Closed |

# Open items for the next iteration

1. Inventory lead review of the decisions taken on 2026-12-02 and marked "pending lead review" (fugitive gases, fireplaces, procurement, categories 11, 12 and 14, Scope 2 confirmation).
2. Supplier specific data for the largest suppliers (fabrics, resin, electronics, gift boxes) to replace spend based factors.
3. Combustion only grid factors by country for category 11.
4. Intensity metrics, training, retention period, independent reviewer, assurance provider and standard.
5. Net zero decision (memo SCE_MSI_Memo_NetZero_v2.md): commitment conditional on a coal exit plan; SBTi validation is paused for companies involved in fossil fuel mining.

# Change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-02 | First draft on the EPA checklist |
| 1.1 | 2026-12-02 | Status labels added after audit |
| 5.1 | 2026-12-02 | Methods: Scope 3 categories 1 to 6 each documented separately (purchase lines, NAICS codes, factors, activity basis), under the common spend based method. Marketing dates removed from the inventory materials |
| 5.0 | 2026-12-02 | Reporting year and base year changed from 2026 to calendar year 2025 (D-BY-01): 2026 is not complete at publication. Gifts follow the mid 2025 population, 8.23 billion (D-BY-02; country populations in country_data_V2); spend based factors deflated with the 2025 CPI-U, 0.9090 (D-BY-03). Workbook v15: Scope 1 15,923,649, Scope 3 31,699,490, gross 47,623,139 t CO₂e; 62 validation checks pass |
| 4.3 | 2026-12-02 | Coal mass balance simplified: no coal leaves the group (D-2.3-R1). Emissions by gas, entity view, financial control comparison, intensity metrics, combined uncertainty, EPR quantities added (workbook v14) |
| 4.2 | 2026-12-02 | Zero grid value rejected (Central African Republic, D-2.9-07); workbook v13; gross total 47,435,440 t CO₂e; full web site with Scope 1, Scope 3, countries, methods, decisions and reports pages |
| 4.1 | 2026-12-02 | Steps 3 to 5: data export, independent validation (60 checks pass), public web page and repository, net zero memo; publication section added |
| 4.0 | 2026-12-02 | Sessions 2.6 to 2.10 closed: HFC-227ea and CO₂ fire suppression (EPA Option 2; Table 3 unit issue recorded), SF₆, wood fireplaces; Scope 2 confirmed zero; accounts payable ledger rebuilt from the procurement requirement in USD with reconciliation; categories 11, 12 and 14 methods and parameters; equity share comparison; previous open items closed, new open items listed; independent checks recorded |
| 3.5 | 2026-12-02 | Session 2.5 closed: eight named reindeer, reindeer specific enteric factor, manure CH₄ and N₂O; independent check recorded |
| 3.4 | 2026-12-02 | Session 2.4 closed: fleet assumptions (freight, modes, distances, intensities, ground diesel), mobile combustion method and EPA Mobile Sources entries; independent check recorded |
| 3.3 | 2026-12-02 | Decision registers drive the workbook build; EPA coverage check; EPA Summary organization information entered; contact set |
| 3.2 | 2026-12-02 | Warehouse heating added (about 14.9 km² at +5°C, 1.49 TWh); independent check recorded |
| 3.1 | 2026-12-02 | Where each source is calculated; EPA Business Travel, Upstream Trans and Dist and Waste sheets intentionally empty (spend based in SCE AP Ledger), with switch rule to activity data |
| 3.0 | 2026-12-02 | Coal mass balance; category 3 note on self produced coal; warehouse heating added to open items |
| 2.9 | 2026-12-02 | No mine methane capture in 2026; intention to capture when conditions allow recorded in Base year |
| 2.8 | 2026-12-02 | Coal mine methane factors agreed (IPCC Tier 1 average) |
| 2.7 | 2026-12-02 | Session 2.2 closed: data center load agreed (0.25 kWh per person per check, PUE 1.1); coal entered in EPA Stationary Combustion (NP2-PS, NP1-BLR); plant average emission rate added; independent check recorded |
| 2.6 | 2026-12-02 | Workshop electricity set at 1.5 kWh per kg of product |
| 2.5 | 2026-12-02 | Assumptions section added (production, product material mix, energy, boundary and reporting) |
| 2.4 | 2026-12-02 | Electricity supply policy decided (plant average mix, no allocation, no certificates); full Scope 2 section: direct line rule, entity level and equity share cases, off grid location and market based methods, PPAs, Scope 2 Quality Criteria, allocation and certificate risks, standard revision |
| 2.3 | 2026-12-02 | Internal power purchase agreements added to Scope 2 treatment |
| 2.2 | 2026-12-02 | Scope 2 treatment documented: direct line, entity level reporting, equity share comparison, certificate policy |
| 2.1 | 2026-12-02 | Efficiencies set (CA02 closed) |
| 2.0 | 2026-12-02 | Rewritten as Santa Claus Enterprises' own corporate IMP; project working details removed; undecided items marked "to be determined" and listed as open items |

# References

1. US EPA Center for Corporate Climate Leadership, Inventory Management Plan Guidance.
2. US EPA Center for Corporate Climate Leadership, GHG Inventory Management Plan Checklist.
3. World Resources Institute and WBCSD, The Greenhouse Gas Protocol: A Corporate Accounting and Reporting Standard, revised edition, 2004.
4. World Resources Institute and WBCSD, Corporate Value Chain (Scope 3) Accounting and Reporting Standard, 2011.
5. World Resources Institute and WBCSD, Technical Guidance for Calculating Scope 3 Emissions, 2013.
6. US EPA Center for Corporate Climate Leadership, Simplified GHG Emissions Calculator, September 2024.
7. IPCC, 2006 Guidelines for National Greenhouse Gas Inventories, Volume 2, Chapter 4.
8. IPCC, 2006 Guidelines for National Greenhouse Gas Inventories, Volume 4, Chapter 10.
9. US EPA, Supply Chain Greenhouse Gas Emission Factors v1.3 by NAICS-6, 2024.
10. United Nations, World Population Prospects 2024, medium variant, mid 2025, via Our World in Data.
11. Ember, Yearly Electricity Data (2026), via Our World in Data.
12. World Bank, What a Waste 3.0 Global Database, version 4, 2026.
13. IPCC, Fifth Assessment Report (AR5), Working Group I, 2013.
14. US Bureau of Labor Statistics, Consumer Price Index for All Urban Consumers (CPI-U), U.S. city average, all items, annual averages 2022 (292.655) and 2025 (321.943).
15. World Resources Institute and WBCSD, GHG Protocol Scope 2 Guidance: An amendment to the GHG Protocol Corporate Standard, 2015.
16. GHG Protocol, Scope 2 Public Consultation Summary of Feedback, July 29, 2026.
17. IPCC Emission Factor Database (EFDB), enteric fermentation, other livestock (reindeer, Finland national inventory).
18. NFPA 2001, Standard on Clean Agent Fire Extinguishing Systems (HFC-227ea flooding factors).
19. IEC 62271-1, High-voltage switchgear and controlgear, Part 1: Common specifications (standard relative leakage rates for SF₆).
