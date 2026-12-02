# About this manual

**Mexicali Urban Liveability Index** — Technical manual: a cookbook of indicators, domains and index

| | |
|---|---|
| Project | Mexicali Urban Liveability Index (*Índice de entornos vivibles para Mexicali*), Mexicali and the Condesa district, Baja California, Mexico |
| Project team | Carl Higgs (RMIT University), Eugen Resendiz, Juan Ernesto Díaz Noguez and the team from Tecnológico de Monterrey |
| Funding | Tecnológico de Monterrey, 2026 |
| Software | Global Healthy and Sustainable City Indicators (GHSCI) 4.15.2 (environment 4.15.0), `mexicali` branch ([`01a8c2a`](https://github.com/healthysustainablecities/global-indicators/tree/01a8c2a518736200121bc23b5db7554f727d6c23)) |
| Analysis run | 2026-09-26; composite goalposts resolved 2026-12-01 from 154,239 sample points |
| Manual built | 2026-12-02 from the ULI repository at `6b8ef4e` |
| Status | Draft for review by the project team. Spanish text drafted for review by Eugen Resendiz and Juan Ernesto Díaz Noguez; where the indicator register gives a rationale only in English, the Spanish edition marks its translation as preliminary. |
| Licence | This manual (text, maps and tables): [CC BY 4.0](../LICENSE.md). The code that builds it, and the rest of the repository: MIT. Input datasets keep their own licences ([Appendix D](D_datasets.md)), and maps and values derived from them remain subject to those terms where they impose conditions (for example, UTCI was modelled with FABDEM terrain, CC BY-NC-SA 4.0). |

**Suggested citation.** Higgs, C., Resendiz, E., Díaz Noguez, J. E. and the Tecnológico de Monterrey team (2026). *Mexicali Urban Liveability Index: technical manual.* Tecnológico de Monterrey and RMIT University. https://github.com/healthysustainablecities/condesa_mexicali_liveability

## What this manual is for

The Mexicali Urban Liveability Index (ULI) summarises how well the everyday environment of each location in Mexicali and the Condesa district supports a healthy, liveable life. It combines 28 indicators across six domains of the Adapted Urban Liveability Framework into one composite measure, for sample points along the pedestrian network, and summarises them for the 100 m grid, census areas (AGEB), blocks (manzanas), and Condesa's lots and subdivisions.

This manual is the **cookbook** for that work. It is written for a team re-implementing the methods, in particular in Reimagina Urbano, where indicators would be recalculated on the fly as environmental conditions change. It also serves as the project's technical record. For each indicator, sub-indicator, domain score and the index itself it gives:

- **identity:** names, variables at each scale, domains and weights;
- **rationale and interpretation:** why it matters, according to the project register, and how to read it;
- **data sources:** the configured records of every dataset it reads, with cross-references to upstream entries;
- **method:** the theory (formulae) and the practice (configuration, GHSCI functions, recalculation);
- **results:** a concise summary of the distribution for the study region (Mexicali, Condesa included) and for Condesa;
- **map:** manzanas across the study region, with Condesa's lots, a legend, scale bar and north arrow.

## How to read an entry

Recipes (R1–R15, [section 3](03_recipes.md)) describe each shared method once; entries cite them. Code references link to the exact line on GitHub at the commit given above. Configuration references point to the copy of the region configuration published with this manual ([`data/MX_Mexicali_2025_ULI.yml`](../data/MX_Mexicali_2025_ULI.yml)), whose comments record why each choice was made.

Scores run from 0 to 100: each indicator is scored between two fixed goalposts, 0 at a floor (for example, no school within reach) and 100 at a target (one at the door), so that Mexicali, Condesa and every area share one scale ([R11](03_recipes.md#r11)). The goalposts are provisional until the team confirms them. Domain and index scores combine those scores, less a penalty for imbalance ([R12](03_recipes.md#r12)). Until 1 December 2026 scores were points above or below the study region average; R11 compares the two.

Nothing in this manual is estimated by hand. Labels, descriptions and readings come from the region configuration. Goalposts and weights come from the parameters the analysis wrote. Classes and units come from the dashboard export, values from the full-precision results GeoPackage, and rationale from the project's indicator register. Where none of these records something, the manual says *Pending*.
