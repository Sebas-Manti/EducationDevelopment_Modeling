# Data sources — World Bank
 
Source description for the raw data layer. Every series pulled into `data/raw/` is
documented here with its World Bank definition, source organization, units, and the
exact endpoint used to retrieve it. Definitions are quoted verbatim from the World
Bank indicator metadata.
 
**Provider:** World Bank — World Development Indicators (WDI), database `source=2`
**Access method:** REST API, retrieved by `scripts/fetch_worldbank.py`
**API base:** `https://api.worldbank.org/v2`
**Coverage retrieved:** all economies, all available years (unfiltered raw snapshot)
 
Per-pull run records (access date, row count, economies, year range, non-null count)
are appended by the fetch script to the "Pull log" section at the bottom.
 
---
 
## Fact indicators
 
Grain: one observation per economy × year × indicator.
 
### `VC.IHR.PSRC.P5` — Intentional homicides (per 100,000 people)
- **Construct (Pinto 2023):** Education → violence
- **Units:** count per 100,000 people
- **Definition (World Bank):** "An intentional homicide is defined as an unlawful death inflicted upon a person with the intent to cause death or serious injury."
- **Source organization:** UNODC Research – Data Portal – Intentional Homicide, UN Office on Drugs and Crime (UNODC)
- **DataBank page:** https://databank.worldbank.org/reports.aspx?source=2&series=VC.IHR.PSRC.P5
- **API endpoint:** `/country/all/indicator/VC.IHR.PSRC.P5`
### `SL.TLF.CACT.FE.NE.ZS` — Labor force participation rate, female (% of female population ages 15+), national estimate
- **Construct (Pinto 2023):** Development → female labor-force participation
- **Units:** percent of female population ages 15+
- **Definition (World Bank):** "Labor force participation rate is the proportion of the population ages 15 and older that is economically active: all people who supply labor for the production of goods and services during a specified period."
- **Source organization:** Labour Force Statistics database (LFS), International Labour Organization (ILO), ILOSTAT (https://ilostat.ilo.org/data/bulk/)
- **Series variant:** This is the **national estimate** (`.NE`) series — national-source survey figures. A separate ILO **modeled** estimate is published under `SL.TLF.CACT.FE.ZS`, harmonized and gap-filled across countries and years.
- **DataBank page:** https://databank.worldbank.org/reports.aspx?source=2&series=SL.TLF.CACT.FE.NE.ZS
- **API endpoint:** `/country/all/indicator/SL.TLF.CACT.FE.NE.ZS`
### `SI.POV.GINI` — Gini index
- **Construct (Pinto 2023):** Development → income inequality (Gini)
- **Units:** index, 0 (perfect equality) to 100 (perfect inequality)
- **Definition (World Bank):** "Gini index measures the extent to which the distribution of income (or, in some cases, consumption expenditure) among individuals or households within an economy deviates from a perfectly equal distribution. A Lorenz curve plots the cumulative percentages of total income received against the cumulative number of recipients, starting with the poorest individual or household. The Gini index measures the area between the Lorenz curve and a hypothetical line of absolute equality, expressed as a percentage of the maximum area under the line. Thus a Gini index of 0 represents perfect equality, while an index of 100 implies perfect inequality."
- **Source organization:** World Bank, Poverty and Inequality Platform
- **DataBank page:** https://databank.worldbank.org/reports.aspx?source=2&series=SI.POV.GINI
- **API endpoint:** `/country/all/indicator/SI.POV.GINI`
### `NY.GDP.MKTP.CD` — GDP (current US$)
- **Construct (Pinto 2023):** Development → GDP
- **Units:** current US dollars
- **Definition (World Bank):** "Gross domestic product is the total income earned through the production of goods and services in an economic territory during an accounting period. It can be measured in three different ways: using either the expenditure approach, the income approach, or the production approach. This indicator is expressed in current prices, meaning no adjustment has been made to account for price changes over time. This indicator is expressed in United States dollars."
- **Source organization:** Country official statistics / National Statistical Organizations & Central Banks; National Accounts data files, OECD; World Bank staff estimates
- **DataBank page:** https://databank.worldbank.org/reports.aspx?source=2&series=NY.GDP.MKTP.CD
- **API endpoint:** `/country/all/indicator/NY.GDP.MKTP.CD`
Full call template: `https://api.worldbank.org/v2/country/all/indicator/{CODE}?format=json&per_page=20000`
 
**Additional indicators in the Pinto (2023) set, not yet sourced:** schooling / escolarización,
fertility, R&D investment. Series codes to be added to this file as they are selected.
 
---
 
## Dimension table — country metadata
 
Grain: one row per economy. Used to attach the join key, the country-vs-aggregate
classification, and grouping fields for analysis.
 
- **API endpoint:** `/country?format=json&per_page=400`
- **Fields:** `id` (ISO 3166-1 alpha-3 code), `iso2Code`, `name`, `region` (`id`, `value`), `incomeLevel` (`id`, `value`), `capitalCity`, `longitude`, `latitude`
- **Join key:** ISO3 — `country.id` in this table equals `countryiso3code` on each fact record.
- **Aggregate classification:** Aggregate rows (e.g. World, regional groups, income groups) carry `region.id = "NA"` and `region.value = "Aggregates"`; sovereign economies carry a real region such as `Latin America & Caribbean`. Aggregate rows are identified here, not in the fact records — a fact row for an aggregate is structurally identical to one for a country.
Reference records:
 
| | Sovereign country (Colombia) | Aggregate (Arab World) |
|---|---|---|
| `id` (ISO3) | `COL` | `ARB` |
| `iso2Code` | `CO` | `1A` |
| `region.value` | `Latin America & Caribbean` | `Aggregates` |
| `incomeLevel.value` | `Upper middle income` | `Aggregates` |
| `capitalCity` | `Bogota` | *(empty)* |
 
---
 
## Pull log
 
_Appended by `fetch_worldbank.py` on each run. Empty until the first pull._
 
<!-- e.g.: - **NY.GDP.MKTP.CD** (gdp_current_usd) — accessed YYYY-MM-DD — N rows, M economies, years A–B, K non-null — `file.csv` — source: <url> -->