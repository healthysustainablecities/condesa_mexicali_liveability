# 3. Method recipes

Each recipe states a shared method once, in theory (what is computed) and in practice (where GHSCI computes it). It ends with what a re-implementation needs to hold to recalculate it. Indicator entries cite these recipes by number.

<a id="r1"></a>
## R1. Sample points and the pedestrian network

**Theory.** Liveability is measured at locations people live and walk from: points every 30 m along the pedestrian network. Each point lies on an edge between two nodes `n1` and `n2`, at along-edge distances `d1` and `d2` from them. A network distance from a point is the lesser of the two routes through its end nodes.

**Practice.**

- The network is built with OSMnx from the configured pedestrian query, which retains private and gated access in Mexicali, with `retain_all` so that disconnected gated communities are kept. Dangles shorter than half the sampling interval are pruned ([`process/subprocesses/_03_create_network_resources.py:1261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_03_create_network_resources.py#L1261) `prune_short_dangles()`).
- Points are generated every `point_sampling_interval` = 30 m along each edge, from its start, excluding trunk roads and ways with `foot = no` ([`process/subprocesses/_07_locate_origins_destinations.py:16`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_07_locate_origins_destinations.py#L16) `nearest_node_locations()`).
- Duplicate points at junctions are dropped, points inside open space removed, and the set restricted to the urban study region.
- Because `sampling.sample_unpopulated_areas` is set, points are kept where no population is recorded (Condesa). One further point per Condesa lot is snapped to its nearest edge within 100 m ([`MX_Mexicali_2025_ULI.yml:108`](../data/MX_Mexicali_2025_ULI.yml#L108)). Lots further than 100 m from a mapped street lie in subdivisions whose streets are not in OpenStreetMap, and are left without a value rather than credited with access they do not have.

The analysis has 154,239 sample points.

**Recalculation.** Hold the points with their `n1`, `n2`, `d1`, `d2` and the network graph (edges with lengths). A network edit changes the graph, and the points on new edges.

<a id="r2"></a>
## R2. Network distance to the nearest destination, censored

**Theory.** For a destination set `D`, attached to the network at the end nodes of its nearest edge with offsets, the node distance is `D(n) = min over destinations (network distance(n, node) + offset)`. The point distance is

```text
d(p) = min( D(n1) + d1 ,  D(n2) + d2 )
```

Distances are searched in bands (300, 500, 1,000, 1,500 m) and censored at the largest: a node with no destination within 1,500 m has no distance, so neither does the point. A point's value can exceed 1,500 m by up to its offset along the edge.

**Practice.**

- Routing is undirected on edge length: pgRouting `pgr_drivingDistance` or, in memory, one Dijkstra from a super-source per destination set, limited to the largest band ([`process/subprocesses/_accessibility_spec.py:955`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L955) `_banded_distances()`, [`process/subprocesses/_accessibility_spec.py:1272`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1272) `_nearest_distances_inmemory()`). Only origins not yet within reach of every destination are re-routed at each larger band.
- Point distances are taken from the node distances ([`process/subprocesses/setup_sp.py:938`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L938) `create_full_nodes()`, [`process/subprocesses/setup_sp.py:1003`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1003) `process_distant_nodes()`).
- Each destination is a configured specification ([`MX_Mexicali_2025_ULI.yml:464`](../data/MX_Mexicali_2025_ULI.yml#L464)). Its distance is `sp_walk_nearest_node_<name>` at points and `avg_walk_dist_<name>` in areas.

**Recalculation.** Adding or removing a destination changes `d` only where it becomes, or stops being, the nearest. Run a Dijkstra from the changed destinations, limited to 1,500 m, and take the minimum with the stored distance; a removal needs the next-nearest, so store the second-nearest or re-route locally.

<a id="r3"></a>
## R3. Banded access, and distance from a disamenity

**Theory.** Binary access within distance `D`: `a = 1` if `d ≤ D`, else 0, where a missing distance (nothing within 1,500 m) is 0. For a disamenity (`direction: avoid`), the indicator is distance *from* it: `b = 1 − a`, so nothing within reach scores 1. For an area, the percentage of its sample points with access, `pct_access_walk_<name>_<D>m` (or `pct_beyond_…`).

**Practice.** [`process/subprocesses/_accessibility_spec.py:1438`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1438) `sample_point_access()`, [`process/subprocesses/setup_sp.py:1263`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1263) `binary_access_score()`. A specification may set its own distances, as the petrol station does (250 m).

<a id="r4"></a>
## R4. Diversity of what is reachable

**Theory.** For a set of `k` configured sub-types, `c_g` is the number of distinct destinations of sub-type `g` reachable within distance `D`. Then

```text
p_g = c_g / Σ c          H = − Σ_{p_g > 0} p_g · ln p_g  /  ln k          (0 … 1)
R   = #{g : c_g > 0} / k                                                  (richness)
```

`k` is the number of configured sub-types, not the number present, so the score is comparable between places. Reaching nothing, or one sub-type only, scores 0. Counts at a point are interpolated from its end nodes, `c(p) = Σ_i (1 − d_i/(d1 + d2)) · c(n_i)`, so they may be fractional.

**Practice.** [`process/subprocesses/_accessibility_spec.py:448`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L448) `diversity_sets()`, [`process/subprocesses/_accessibility_spec.py:1085`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1085) `_banded_counts()`, [`process/subprocesses/_accessibility_spec.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L615) `normalised_entropy()`, [`process/subprocesses/_accessibility_spec.py:642`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L642) `richness()`. Sets are configured under [`MX_Mexicali_2025_ULI.yml:595`](../data/MX_Mexicali_2025_ULI.yml#L595). The ULI uses `sp_walk_diversity_<set>_500m`.

**Recalculation.** A destination added within `D` of a point adds 1 to its sub-type's count; recompute `H` at the points affected.

<a id="r5"></a>
## R5. Straight-line catchments

**Theory.** `d(p)` is the straight-line distance to the nearest station, searched to `max_distance`. Beyond it there is no value.

**Practice.**

- Each specification reads its own file and filter, clipped to the study region buffered by `max_distance` and outside the exclusion region ([`process/subprocesses/_euclidean_accessibility.py:66`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L66) `resolve_spec()`, [`process/subprocesses/_euclidean_accessibility.py:177`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L177) `import_destinations()`).
- The nearest station is found by a KNN search ([`process/subprocesses/_euclidean_accessibility.py:247`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L247) `nearest_distances()`).
- Outputs are `sp_euclid_dist_<name>` and `avg_euclid_dist_<name>` ([`MX_Mexicali_2025_ULI.yml:679`](../data/MX_Mexicali_2025_ULI.yml#L679)).

<a id="r6"></a>
## R6. Level of traffic stress and the low-stress cycling network

**Theory.** Each link gets a level of traffic stress (LTS) from 1 (suitable for all) to 4, from its cycling facility, speed and assumed traffic. The low-stress network is the links with LTS ≤ 2 where cycling (or walking the bike) is permitted. Distance to the nearest destination along it follows R2, with bands of 500, 1,000, 2,000 and 5,000 m. The rules are in the entry [Cycling network by level of traffic stress](entries/lts_network.md).

**Practice.** [`process/subprocesses/_cycling_lts_network.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_lts_network.py#L615) `assign_lts()`, [`process/subprocesses/_cycling_lts_network.py:685`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_lts_network.py#L685) `add_impedance()`, [`process/subprocesses/_cycling_accessibility.py:461`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_accessibility.py#L461) `cycling_poi_distance()`. Output: `sp_cycle_safe_nearest_node_<dest>`.

<a id="r7"></a>
## R7. Linking externally prepared indicators

**Theory.** A value prepared outside GHSCI for a set of areas is attached to the matching reference areas and then replicated to the sample points the areas contain, so that it can be scored like any other indicator.

**Practice.**

- **Match by identifier** (`match: id`, UTCI) or **by geometry** (`match: geometry`, the work-package file, which has no identifiers) ([`process/subprocesses/_linkage_indicators.py:403`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L403) `match_by_geometry()`). By geometry, an exact normalised match is tried first; failing that, the reference area holding the largest share, if at least half.
- Parts matched to one area are combined as an area-weighted mean ([`process/subprocesses/_linkage_indicators.py:479`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L479) `combine_matched()`).
- `null_as` fills missing values, then `mask` blanks unreliable ones ([`process/subprocesses/_linkage_indicators.py:512`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L512) `apply_rules()`).
- **To sample points:** from the first configured layer holding a value, by containment or within a distance ([`process/subprocesses/_linkage_indicators.py:537`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L537) `sample_point_values()`), giving `sp_<prefix><column>`. These are replicated values: every point in an area has that area's value.

<a id="r8"></a>
## R8. Earth Engine: heat vulnerability and large green space

**Theory.**

- **GUHVI** (Turner et al. 2025) combines exposure, sensitivity and adaptive capability, each a mean of inputs min–max normalised to 0–100 within the region. Details are in the entry [GUHVI and its inputs](entries/guhvi.md).
- **Large public urban green space** is public open space of at least 1 ha with annual mean NDVI ≥ 0.2.

**Practice.** [`process/subprocesses/_earth_engine_indicators.py:846`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_earth_engine_indicators.py#L846) `guhvi_analysis()`, [`process/subprocesses/_earth_engine_indicators.py:1105`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_earth_engine_indicators.py#L1105) `normalise_band()`. Sample points take the value of the GUHVI cell containing them. Access to large green space follows R2 and R3 at 500 m. These need the Earth Engine container and `gee: true`.

<a id="r9"></a>
## R9. Walkability, and its attenuation by thermal comfort

**Theory.**

```text
DL   = a_fresh_food_market(300) + a_convenience(300) + a_pt_any(300)          (0 … 3)
W    = z(DL) + z(population density) + z(intersection density)
         z(x) = (x − mean(x)) / sd(x), over all urban sample points (sample SD)
h′   = clip( (UTCI − 30) / (50 − 30), 0, 1 )
W_tm = percentile_rank(W) · (1 − λ · h′),   λ = 0.5
```

The densities are neighbourhood averages within 1,000 m along the network. The percentile rank averages ties and lies in (0, 1]. Attenuation by multiplication means shade cannot make up for having nothing to walk to: a place with nothing within reach scores low however cool it is.

**Practice.** [`process/subprocesses/_11_neighbourhood_analysis.py:116`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_11_neighbourhood_analysis.py#L116) `compute_nodes_pop_intersect_density()`, [`process/subprocesses/_walkability_variants.py:275`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L275) `compute_variants()`, [`process/subprocesses/_walkability_variants.py:270`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L270) `percentile_rank()`, [`process/subprocesses/_walkability_variants.py:261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L261) `rescale()` ([`MX_Mexicali_2025_ULI.yml:909`](../data/MX_Mexicali_2025_ULI.yml#L909)). The bounds each heat measure was re-scaled between are recorded in the comment of the `sample_points_walkability` table. The observed 5th and 95th percentiles of daytime UTCI were 43.8 and 46.0 °C.

<a id="r10"></a>
## R10. Transforms: soft thresholds and stepped ladders

**Theory.** A distance enters the index through a transform, so that being nearer counts, but less so far past a threshold:

```text
soft threshold:  s(d) = 1 / (1 + exp( k · (d − t) / t )),   k = 5
                 s(0) ≈ 0.993,  s(t) = 0.5,  s(2t) ≈ 0.007;  missing d → 0
stepped ladder:  s(d) = score of the first step with d ≤ distance;  beyond or missing → beyond score
```

For example, with a 300 m threshold, 150 m scores 0.92, 300 m scores 0.50 and 450 m scores 0.08. GHSCI warns if the censoring distance is below `2t`. That is why distances are searched to 1,500 m (five times 300 m) and police stations to 45 km.

**Practice.** [`process/subprocesses/_composite_index.py:1590`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1590) `soft_threshold()`, [`process/subprocesses/_composite_index.py:474`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L474) `stepped_score()`, [`process/subprocesses/_composite_index.py:1637`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1637) `prepare()`. Each indicator's `transform` is in [`MX_Mexicali_2025_ULI.yml:1019`](../data/MX_Mexicali_2025_ULI.yml#L1019).

<a id="r11"></a>
## R11. Normalisation: the Adjusted Mazziotta–Pareto Index (AMPI)

**Theory.** Each prepared indicator `x` (transformed where it has a transform) is re-scaled against goalposts:

```text
r = 100 ± 60 · (x − Ref) / (Max − Min)        + where higher is better, − where lower is better
Ref = mean of x over all sample points of the study region
Min, Max = Ref ∓ (sup − inf) / 2              inf, sup = observed minimum and maximum
```

So `Max − Min` is the observed range, and each indicator's scores span 60 points, with the study region average at 100.

- They span exactly 70–130 only where the average lies midway between the observed minimum and maximum.
- A skewed indicator's span is off-centre. Public transport within 300 m averages 0.06 on a 0–0.99 range, so its scores run from 96 to 156.

This reference-centred form is the one Mazziotta and Pareto give for scoring relative to a reference value. In their basic AMPI, `Ref` is instead the midpoint of fixed goalposts, `r = 70 + 60·(x − Min)/(Max − Min)`, so every indicator spans exactly 70–130 ([R15](#r15)).

An indicator with configured goalposts uses those. The GUHVI sub-indices have goalposts of 0 and 100, but their `Ref` is still the study region average.

The 2019 ULI compressed outliers to within 3 SD of the mean (Higgs et al. 2019), because z-scores have no bounds. That is not done here: the AMPI's min–max goalposts already fix every indicator's span at 60 points (`outliers: none`). An indicator that does not vary is dropped with a warning. Polarity is configured, or inferred from the variable's name.

**Practice.** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:285`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L285) `infer_polarity()`. The goalposts used are written to `MX_Mexicali_2025_ULI_composite_<index>_parameters.yml`, published with this manual ([`data/`](../data/)) and tabulated in [Appendix C](C_goalposts.md). Each indicator's skewness, kurtosis and tied share are recorded there too (`distribution`).

<a id="r12"></a>
## R12. Aggregation: domains, shared indicators and the index

**Theory.** The index combines scores with the Mazziotta–Pareto formula: the mean of the scores, less a penalty that grows with how unequal they are. Doing well on some components cannot then wholly make up for doing badly on others. Three terms appear in what follows: *weight*, *share* and *effective weight*. Only the first comes from the published method, and it is 1 throughout:

| | Higgs et al. (2019) | Mazziotta & Pareto (2022) | This index |
|---|---|---|---|
| Structure | 7 indicators, one flat set | any | indicators → 6 domains → index, the same formula at each level |
| Formula | `z̄ − s²/z̄` | `M − S·cv`, with M and S weighted | `M − S·cv`, with M and S weighted |
| **Weight** | none (all equal) | a weight per component | **1 for every indicator and every domain**: equal weights reproduce the 2019 formula exactly |
| **Share** | – | – | ours, not in either source: an indicator the variable sheet places in `k` domains counts `1/k` in each (½ in two, ⅓ in three) |
| **Effective weight** | – | – | a consequence, not a setting: the share of the index's mean level each indicator ends up with |

In the formulas, each indicator weighs `weight × share` in a domain. That is 1 for an indicator in one domain, and `1/k` for one shared by `k`, so that in all it counts no more than an indicator in a single domain:

```text
w_i = weight_i · share_{i,d} / Σ_j weight_j · share_{j,d}       (over indicators with a value)
M   = Σ w_i r_i        S = √( Σ w_i (r_i − M)² )        cv = S / M
domain = M − S · cv                       (penalty S·cv: imbalance lowers the score)
index  = the same over the six scored domains, each weight W_d = 1
reported score = score − 100              (centre: 0; the penalty is reported as is)
```

The penalty divides by the mean, which is why scores are calculated at 100 and reported less 100. A point is scored only where all of a domain's indicators and all domains have a value (`min_valid`: all).

The domains count equally, so an indicator in a domain with few members counts for more in the index than one in a crowded domain. An indicator's **effective weight** is its share of the index's mean level:

```text
e_i = Σ_d (W_d / Σ W) · (weight_i · share_{i,d} / Σ_j weight_j · share_{j,d})
```

For Mexicali these range from 1.7% to 6.2%. Effective weights describe the mean level only: the penalty depends on the values.

**Custom weights on the dashboard.** The settings panel multiplies these weights, from 0 (set aside) to 3, for any domain and any indicator. An indicator's multiplier scales each of its shares alike. In the browser the index is then recalculated by the same formula, but from each area's average indicator scores (the *index of averages*), whereas published scores are the *average of the indices* of an area's sample points ([R13](#r13)). Even at equal weights the two differ a little. In the September results, the median difference is +0.4 points for manzanas and 0.0 for Condesa lots, rising to +1.0 for AGEBs. The dashboard therefore labels a weighted score as exploratory. [R15](#r15) turns this into a recalculation that is exact by construction.

**Practice.** [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:891`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L891) `share_of()`, [`process/subprocesses/_composite_index.py:1165`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1165) `effective_weights()`; in the dashboard, `ampi()` in `dashboard/js/uli.js`.

**Variants.** `uli_plain` replaces attenuated walkability with walkability alone and activates thermal comfort as an ambient environment indicator, against its own goalposts ([`process/subprocesses/_composite_index.py:965`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L965) `expand_variants()`).

<a id="r13"></a>
## R13. From sample points to areas

**Theory.** Scores are computed at sample points and then averaged. An area's index score is the mean of its points' index scores, not a composite of the area's mean domain scores.

| Area | Value |
|---|---|
| 100 m grid | unweighted mean of the sample points in the cell |
| AGEB, region (study region) | mean of grid cells weighted by `pop_est × area share` |
| Manzanas | unweighted mean of the sample points within 30 m |
| Condesa lots | unweighted mean of the sample points within 15 m |
| Subdivisions, region (Condesa) | mean of lots (each 3.2 residents) by area share |

Access columns (`pct_*`) are multiplied by 100 on aggregation.

**Practice.** [`process/subprocesses/_12_aggregation.py:1047`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_12_aggregation.py#L1047) `_propagate_sample_point_columns()`, [`process/subprocesses/_12_aggregation.py:666`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_12_aggregation.py#L666) `custom_aggregation()`, [`process/subprocesses/_12_aggregation.py:951`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_12_aggregation.py#L951) `_custom_area_query()`, [`process/subprocesses/_composite_index.py:2256`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2256) `propagate()`. The aggregation plans are recorded in the database's `aggregation_plans` table.

<a id="r14"></a>
## R14. Frozen goalposts and recalculating a scenario

The goalposts make scores comparable: a scenario scored against the baseline's goalposts is on the same scale, and its scores may move beyond 70–130 if it improves on the best observed. To recalculate a sample point after a change, for example a new park, a shaded street or a new school:

```python
params = yaml.safe_load(open('MX_Mexicali_2025_ULI_composite_uli_parameters.yml'))

def indicator_score(i, raw):                    # raw: the point's measured value
    spec = params['indicators'][i]
    x = transform(spec['transform'], raw)        # R10: soft threshold, steps, or as is
    sign = 1 if spec['polarity'] == 'positive' else -1
    return 100 + sign * 60 * (x - spec['reference']) / (spec['max'] - spec['min'])

def mpi(scores, weights):                        # R12
    w = {i: weights[i] / sum(weights[j] for j in scores) for i in scores}
    M = sum(w[i] * scores[i] for i in scores)
    S = (sum(w[i] * (scores[i] - M) ** 2 for i in scores)) ** 0.5
    return M - S * S / M

r = {i: indicator_score(i, raw[i]) for i in params['indicators']}
domains = {d: mpi({i: r[i] for i in r if d in params['indicators'][i]['domains']},
                  {i: params['indicators'][i]['weight'] * params['indicators'][i]['domains'][d]
                   for i in r if d in params['indicators'][i]['domains']})
           for d in params['domains']}
uli = mpi(domains, params['domains']) - 100     # report as points from the average
```

Then average to areas as in R13. A useful check of a re-implementation: re-scoring the baseline's measured values against these goalposts should reproduce the published `sp_index_uli` (this manual has not run that check, which needs the sample point tables in the database). GHSCI does this with `r.composite_index(goalposts=…)` ([`process/subprocesses/_composite_index.py:1948`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1948) `load_goalposts()`).

What changes when:

- **A destination** (shop, school, stop): recompute its distances (R2), diversity counts (R4) and walkability's daily living score (R9) near it.
- **Shade, vegetation or materials:** the linked UTCI and NDVI of the areas affected (R7), then walkability's attenuation (R9).
- **Streets or crossings:** the network, hence every distance near the change (R2), intersection density (R9) and, for cycling, LTS (R6).
- **New residents:** population density (R9) and population weights in areas (R13).

For recalculating small areas with user weights, as an interactive planning tool needs, and on a 0–100 scale, see [R15](#r15).

<a id="r15"></a>
## R15. Recalculating with user weights on a 0–100 scale (proposed)

*A proposal for the Reimagina Urbano tool, not yet the published index. The published index remains R11–R14. The goalposts below await the team's confirmation. A note for the funders sets out the reasoning: [`docs/notes/uli_0_100_scale_and_weights_en.md`](../../notes/uli_0_100_scale_and_weights_en.md).*

**Theory.** The published scores are relative: 0 is the study region average. To place Mexicali, Condesa and every manzana or lot on one scale, without a reference region, each indicator is scored against **fixed goalposts**. Its `Min` is a floor (for example, no school within reach) and its `Max` a target (one at the door). This is Mazziotta and Pareto's basic AMPI, so the aggregation is unchanged; only the goalposts and the reported scale differ.

```text
1. indicator   x  = clip(x, Min, Max)
               r  = 70 + 60 · (x − Min)/(Max − Min)      higher is better
               r  = 130 − 60 · (x − Min)/(Max − Min)     lower is better
2. domain      R12 on r, with weight × share fixed
3. index       R12 over the domain scores, with the user's domain weights W_d (default 1)
4. report      s  = (r − 70) / 0.6                       0–100, for indicators, domains and index
```

Step 4 is a linear relabelling of the 70–130 scale. Equivalently, from 0–100 scores with weighted mean `M` and standard deviation `S`:

```text
score = M − 0.6 · S² / (70 + 0.6 · M)
```

- **Do not use `M − S²/M` on 0–100.** It is not the same formula, and for low scores the penalty becomes enormous.
- **Bounds.** With inputs capped at the goalposts the score stays within 0–100, since `S² ≤ M(100 − M)`. It is 100 only when every input is 100, and 0 only when every input is 0. It equals the mean when the inputs are balanced.

**User weights** apply to the six domains only, as the AARP Livability Index's sliders apply to its categories:

- Only their ratios matter, and 0 removes a domain.
- They enter both the mean and the standard deviation, so a down-weighted weak domain also adds less to the penalty (Mazziotta & Pareto 2022).
- Indicator weights stay at 1 × share, so that the index keeps its meaning while users express their priorities.
- The default, equal domains, is the index; a weighted result is the user's own view.

**Small areas and regions.**

- **A small area** (manzana or lot) is scored from the averages of its indicators *as scored*. For example, use the average soft-threshold access to a school ([R10](#r10)), not the average distance to one. `r` is linear in `x`, so these averages give exactly the area's average indicator score.
- **A larger area** (AGEB, subdivision, Condesa, Mexicali) is the population-weighted mean of its small areas' scores ([R13](#r13)).
- **Why not score a whole region's averages directly?** Averaging over a large area evens out imbalances before the penalty sees them. In the September results that flatters Mexicali by 4.3 points and Condesa by 1.9.
- **A scenario** changes an area's averages and repeats steps 1–4. The goalposts are fixed, so no other area moves, and the baseline is scored the same way.

**Proposed goalposts** ([`data/uli_100_goalposts_proposed.csv`](../data/uli_100_goalposts_proposed.csv)):

- Access scores, diversity shares and access shares run 0 → 1, natural blue space 60 → 100 (its ladder), and the GUHVI sub-indices 0 → 100.
- Three goalposts are set by judgement: NDVI 0 → 0.3; major road within 300 m, 4 km → 0 (lower is better); block perimeter 2 km → 400 m (lower is better). Varying each moves the study region's score by at most 1.2 points.
- Two indicators are still relative by construction: the GUHVI sub-indices, which are scaled between the city's minimum and maximum, and walkability, a rank within Mexicali.

**Worked example: a median manzana** (`0200200010184042`; equal domain weights). Safety and protection, from its indicators:

| Indicator | `x` (area average) | Min → Max | Polarity | Score (0–100) | Share |
|---|---|---|---|---|---|
| Major road within 300 m | 1,983 m | 0 → 4,000 | lower | 50.4 | ½ |
| Block perimeter | 547 m | 400 → 2,000 | lower | 90.8 | ⅓ |
| Police station within 2 km (soft) | 0.909 | 0 → 1 | higher | 90.9 | ⅓ |
| Fire station within 3 km (soft) | 0.961 | 0 → 1 | higher | 96.1 | ⅓ |
| Low-stress cycling to food within 1.5 km (soft) | 0.940 | 0 → 1 | higher | 94.0 | ⅓ |

Weights ∝ shares, so `M = 81.3`, `S = 19.0`, penalty `0.6·19.0²/(70 + 0.6·81.3) = 1.8`, and the domain scores **79.5**. The index, from the six domains:

| Domain | M | S | Penalty | Score |
|---|---|---|---|---|
| Ambient environment | 23.8 | 18.5 | 2.4 | 21.4 |
| Built environment | 49.6 | 38.6 | 9.0 | 40.6 |
| Economic development | 53.1 | 43.7 | 11.3 | 41.8 |
| Mobility and transport | 53.1 | 40.0 | 9.4 | 43.7 |
| Safety and protection | 81.3 | 19.0 | 1.8 | 79.5 |
| Social infrastructure | 36.8 | 29.4 | 5.6 | 31.2 |
| **Index** (equal weights) | 43.0 | 18.0 | 2.0 | **41.0** |
| **Index** (safety × 2) | 48.2 | 21.0 | 2.7 | **45.6** |

On the published relative scale, this manzana scores +1.0.

**A reference implementation:**

```python
def indicator_score(x, lo, hi, polarity):           # step 1, 0-100
    x = min(max(x, lo), hi)
    s = 100 * (x - lo) / (hi - lo)
    return s if polarity == 'positive' else 100 - s

def mpi_100(scores, weights):                         # steps 2-4 on 0-100
    total = sum(w for w in weights.values() if w > 0)
    w = {k: v / total for k, v in weights.items() if v > 0}
    M = sum(w[k] * scores[k] for k in w)
    S2 = sum(w[k] * (scores[k] - M) ** 2 for k in w)
    return M - 0.6 * S2 / (70 + 0.6 * M)

def uli_100(x, goalposts, params, domain_weights=None):
    """x: {indicator: area average}; goalposts: {indicator: (min, max)};
    params: the parameters file (polarity, and shares under 'domains')."""
    ind = params['indicators']
    s = {i: indicator_score(x[i], *goalposts[i], ind[i]['polarity']) for i in ind}
    domains = {
        d: mpi_100({i: s[i] for i in ind if d in ind[i]['domains']},
                   {i: ind[i]['weight'] * ind[i]['domains'][d]
                    for i in ind if d in ind[i]['domains']})
        for d in params['domains']
    }
    weights = {d: (domain_weights or {}).get(d, 1.0) for d in domains}
    return mpi_100(domains, weights), domains
```

**Checking an implementation.** [`data/uli_100_test_vectors.csv`](../data/uli_100_test_vectors.csv) holds eight areas: Mexicali, Condesa, and the 10th, 50th and 90th percentile manzanas and Condesa lots. For each it gives:

- each indicator's area average (`x__<id>`) and 0–100 score (`s100__<id>`);
- each domain's score (`<domain>_100`) and the index (`uli_100`);
- the index with each domain doubled (`_x2`) and removed (`_off`).

An implementation should reproduce them to rounding. The two region rows score each region's own averages, to check the formula. The reported scores for Mexicali and Condesa are the population-weighted means of their small areas: 41.6 and 19.7 in the September results.

**Practice.** The prototype [`build/manual/scale_0_100.py`](../../../build/manual/scale_0_100.py) recovers each area's averages from its published scores (exact on the 100 m grid), and re-scores them as above. It reproduces the dashboard's `ampi()` to six decimals. GHSCI scores the index this way at sample points when a composite index sets `scale: '0-100'`, which implies `reference: midpoint` and `clip: true`, and gives every indicator `goalposts`: [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`. Scored this way, the eight test areas match the test vectors to within 0.00003 (`build/_work/scale_0_100/check_ghsci_scale.py`). The Mexicali configuration has no such index yet: it awaits confirmation of the goalposts.
