# 3. Method recipes

Each recipe states a shared method once, in theory (what is computed) and in practice (where GHSCI computes it). It ends with what a re-implementation needs to hold to recalculate it. Indicator entries cite these recipes by number.

The calculations in the theory boxes are written as short Python, with full-word names and a one-sentence comment (`# …`) before each step saying what it does. They show the calculation for one sample point; a name beginning `all_` (such as `all_values`) stands for the same measure at every sample point of the study region. They are written to be read, and to be checked against: GHSCI's own code, linked under *Practice*, does the same over whole tables at once.

<a id="r1"></a>
## R1. Sample points and the pedestrian network

**Theory.** Liveability is measured at locations people live and walk from: points every 30 m along the pedestrian network. Each point lies on an edge (a stretch of street or path) between two nodes (junctions or dead ends). The database calls these end nodes `n1` and `n2`, and the point's distances to them along the edge `d1` and `d2`. A network distance from a point is the shorter of the two routes, one leaving the edge by each end node.

**Practice.**

- The network is built with OSMnx from the configured pedestrian query, which retains private and gated access in Mexicali, with `retain_all` so that disconnected gated communities are kept. Dangles shorter than half the sampling interval are pruned ([`process/subprocesses/_03_create_network_resources.py:1261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_03_create_network_resources.py#L1261) `prune_short_dangles()`).
- Points are generated every `point_sampling_interval` = 30 m along each edge, from its start, excluding trunk roads and ways with `foot = no` ([`process/subprocesses/_07_locate_origins_destinations.py:16`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_07_locate_origins_destinations.py#L16) `nearest_node_locations()`).
- Duplicate points at junctions are dropped, points inside open space removed, and the set restricted to the urban study region.
- Because `sampling.sample_unpopulated_areas` is set, points are kept where no population is recorded (Condesa). One further point per Condesa lot is snapped to its nearest edge within 100 m ([`MX_Mexicali_2025_ULI.yml:108`](../data/MX_Mexicali_2025_ULI.yml#L108)). Lots further than 100 m from a mapped street lie in subdivisions whose streets are not in OpenStreetMap, and are left without a value rather than credited with access they do not have.

The analysis has 154,239 sample points.

**Recalculation.** Hold the points with their `n1`, `n2`, `d1`, `d2` and the network graph (edges with lengths). A network edit changes the graph, and the points on new edges.

<a id="r2"></a>
## R2. Network distance to the nearest destination, censored

**Theory.** Each destination of a set (all supermarkets, say) is attached to the network at the end nodes of its nearest edge, with the short *offset* from that node to the destination itself.

```python
# A node's distance is the shortest route along the network from it to any destination of the set, offset included.
node_distance[node] = min(network_distance(node, attached_node) + offset
                          for attached_node, offset in destination_attachments)

# A sample point can leave its edge by either end, so its distance is the shorter of the two routes.
point_distance = min(node_distance[n1] + d1, node_distance[n2] + d2)
```

Distances are searched in bands (300, 500, 1,000, 1,500 m) and *censored* at the largest: a node with no destination within 1,500 m has no distance, so neither does the point. A point's value can exceed 1,500 m by up to its distance along the edge to its node.

**Practice.**

- Routing is undirected on edge length: pgRouting `pgr_drivingDistance` or, in memory, one Dijkstra from a super-source per destination set, limited to the largest band ([`process/subprocesses/_accessibility_spec.py:955`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L955) `_banded_distances()`, [`process/subprocesses/_accessibility_spec.py:1272`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1272) `_nearest_distances_inmemory()`). Only origins not yet within reach of every destination are re-routed at each larger band.
- Point distances are taken from the node distances ([`process/subprocesses/setup_sp.py:938`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L938) `create_full_nodes()`, [`process/subprocesses/setup_sp.py:1003`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1003) `process_distant_nodes()`).
- Each destination is a configured specification ([`MX_Mexicali_2025_ULI.yml:464`](../data/MX_Mexicali_2025_ULI.yml#L464)). Its distance is `sp_walk_nearest_node_<name>` at points and `avg_walk_dist_<name>` in areas.

**Recalculation.** Adding or removing a destination changes a point's distance only where it becomes, or stops being, the nearest. Run a Dijkstra from the changed destinations, limited to 1,500 m, and take the minimum with the stored distance; a removal needs the next-nearest, so store the second-nearest or re-route locally.

<a id="r3"></a>
## R3. Banded access, and distance from a disamenity

**Theory.** Banded access is a yes-or-no measure: is the nearest destination within a given distance (the *band*, such as 500 m)?

```python
# A point has access (1) if its nearest destination lies within the band, and none (0) if it is further or none was found within 1,500 m.
access = 1 if point_distance is not None and point_distance <= band else 0

# For a disamenity (direction: avoid), such as a petrol station, the indicator is being beyond the band instead: 1 where access is 0.
beyond = 1 - access

# For an area, the indicator is the percentage of its sample points with access (or beyond).
percent_with_access = 100 * sum(access_at_each_point) / number_of_points
```

The area columns are named `pct_access_walk_<name>_<band>m` (or `pct_beyond_…`).

**Practice.** [`process/subprocesses/_accessibility_spec.py:1438`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1438) `sample_point_access()`, [`process/subprocesses/setup_sp.py:1263`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1263) `binary_access_score()`. A specification may set its own distances, as the petrol station does (250 m).

<a id="r4"></a>
## R4. Diversity of what is reachable

**Theory.** A diversity set is a list of configured sub-types (for food, say: supermarket, market, bakery …). Diversity asks how *evenly* what can be reached is spread across all of them, using normalised Shannon entropy, a standard measure of evenness.

```python
# Count, at each node, the distinct destinations of each sub-type reachable within 500 m along the network.
node_count[node] = {sub_type: reachable_within(node, sub_type, 500) for sub_type in sub_types}

# A point's count blends its two end nodes' counts, giving the nearer node more weight, so it may be fractional.
point_count = {sub_type: (1 - d1 / (d1 + d2)) * node_count[n1][sub_type]
                         + (1 - d2 / (d1 + d2)) * node_count[n2][sub_type]
               for sub_type in sub_types}

# Each sub-type's proportion is its count divided by the total count over all sub-types.
total = sum(point_count.values())
proportions = [count / total for count in point_count.values() if count > 0]

# Diversity runs from 0 (one sub-type or nothing reachable) to 1 (every configured sub-type in equal number).
diversity = -sum(p * math.log(p) for p in proportions) / math.log(len(sub_types))

# Richness, reported alongside, is the share of configured sub-types with at least one destination reachable.
richness = sum(1 for count in point_count.values() if count > 0) / len(sub_types)
```

The divisor is the number of sub-types *configured*, not the number present, so the score is comparable between places: reaching two of seven food sub-types does not score as though two were all there were.

**Practice.** [`process/subprocesses/_accessibility_spec.py:448`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L448) `diversity_sets()`, [`process/subprocesses/_accessibility_spec.py:1085`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1085) `_banded_counts()`, [`process/subprocesses/_accessibility_spec.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L615) `normalised_entropy()`, [`process/subprocesses/_accessibility_spec.py:642`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L642) `richness()`. Sets are configured under [`MX_Mexicali_2025_ULI.yml:595`](../data/MX_Mexicali_2025_ULI.yml#L595). The ULI uses `sp_walk_diversity_<set>_500m`.

**Recalculation.** A destination added within 500 m of a point adds 1 to its sub-type's count; recompute diversity at the points affected.

<a id="r5"></a>
## R5. Straight-line catchments

**Theory.** A sample point's distance is the straight-line distance to the nearest station (police or fire), searched only as far as the configured search limit, `max_distance`. A point with no station within that limit has no value.

**Practice.**

- Each specification reads its own file and filter, clipped to the study region buffered by `max_distance` and outside the exclusion region ([`process/subprocesses/_euclidean_accessibility.py:66`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L66) `resolve_spec()`, [`process/subprocesses/_euclidean_accessibility.py:177`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L177) `import_destinations()`).
- The nearest station is found by a KNN search ([`process/subprocesses/_euclidean_accessibility.py:247`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L247) `nearest_distances()`).
- Outputs are `sp_euclid_dist_<name>` and `avg_euclid_dist_<name>` ([`MX_Mexicali_2025_ULI.yml:679`](../data/MX_Mexicali_2025_ULI.yml#L679)).

<a id="r6"></a>
## R6. Level of traffic stress and the low-stress cycling network

**Theory.** Each link gets a level of traffic stress (LTS) from 1 (suitable for all) to 4, from its cycling facility, speed and assumed traffic. The low-stress network is the links at LTS 1 or 2 where cycling (or walking the bike) is permitted. Distance to the nearest destination along it follows R2, with bands of 500, 1,000, 2,000 and 5,000 m. The rules are in the entry [Cycling network by level of traffic stress](entries/lts_network.md).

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

**Theory.** Walkability combines three things that make walking practical: everyday destinations nearby, enough people living around to support them, and a connected street network. In Mexicali's heat, the published index then lowers walkability where daytime thermal comfort is poor.

```python
# Daily living counts how many of three everyday destinations have one within 300 m (each 1 or 0), from 0 to 3.
daily_living = fresh_food_market_within_300m + convenience_within_300m + public_transport_within_300m

# A standard score (z-score) says how many standard deviations a value lies above (+) or below (−) the average of all urban sample points.
def standard_score(value, all_values):
    return (value - statistics.mean(all_values)) / statistics.stdev(all_values)

# Walkability adds the three standard scores, so that each part counts equally whatever its units.
walkability = (standard_score(daily_living, all_daily_living)
               + standard_score(population_density, all_population_density)
               + standard_score(intersection_density, all_intersection_density))

# Heat discomfort places daytime felt temperature (UTCI, °C) on a scale from 0 at 30 °C to 1 at 50 °C, holding cooler or hotter values at 0 or 1.
heat_discomfort = min(max((daytime_utci - 30) / (50 - 30), 0), 1)

# The walkability rank is the share of urban sample points no more walkable than this one, from just above 0 to 1.
walkability_rank = sum(other <= walkability for other in all_walkability) / len(all_walkability)

# The heat weight is the most that heat can take away: half the rank at 50 °C or hotter, nothing at 30 °C or cooler.
heat_weight = 0.5

# Walkability in heat is the walkability rank, reduced in proportion to heat discomfort.
walkability_in_heat = walkability_rank * (1 - heat_weight * heat_discomfort)
```

- The **standard deviation** measures how widely values spread around their average: about two-thirds of values usually lie within one standard deviation of it. Standard scores put measures in different units (people per km², intersections per km², a count of destinations) on a common footing. GHSCI uses the sample standard deviation, as `statistics.stdev` does.
- The **densities** are neighbourhood averages within 1,000 m along the network.
- The **rank** is used, rather than walkability itself, because walkability has no fixed bounds, while the rank always runs from 0 to 1, so that "half" means the same everywhere. Points with equal walkability share the average of their ranks.
- **30 °C and 50 °C** are fixed bounds of the felt temperature scale, not Mexicali's own range: nine in ten of the city's sample points lie between 43.8 and 46.0 °C (the 5th and 95th percentiles), and all of the city is very hot.
- **Multiplying** rather than adding means shade cannot make up for having nothing to walk to: a place with nothing within reach scores low however cool it is.

In the configuration the heat weight is `attenuation` and the bounds are the heat measure's `range`; the database names walkability in heat `sp_walk_idx_300_tm`.

**Practice.** [`process/subprocesses/_11_neighbourhood_analysis.py:116`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_11_neighbourhood_analysis.py#L116) `compute_nodes_pop_intersect_density()`, [`process/subprocesses/_walkability_variants.py:275`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L275) `compute_variants()`, [`process/subprocesses/_walkability_variants.py:270`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L270) `percentile_rank()`, [`process/subprocesses/_walkability_variants.py:261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L261) `rescale()` ([`MX_Mexicali_2025_ULI.yml:909`](../data/MX_Mexicali_2025_ULI.yml#L909)). The bounds each heat measure was re-scaled between are recorded in the comment of the `sample_points_walkability` table.

<a id="r10"></a>
## R10. Transforms: soft thresholds and stepped ladders

**Theory.** A distance enters the index through a transform, so that being nearer counts, but less and less once past a threshold. Most distances use a *soft threshold*; a few use a published *stepped ladder*.

```python
# The threshold is the distance at which access counts for half, for example 300 m.
threshold = 300

# The steepness (k in the configuration) sets how sharply access falls around the threshold; the higher it is, the closer to a yes-or-no cut-off.
steepness = 5

# A point with no destination found within the distance searched scores 0.
if point_distance is None:
    access_score = 0

# Otherwise the score follows an S-shaped (logistic) curve: about 1 beside the destination, 0.5 at the threshold, near 0 at twice the threshold.
else:
    access_score = 1 / (1 + math.exp(steepness * (point_distance - threshold) / threshold))


# A stepped ladder scores a distance by the first step it lies within; anything further, or not found, takes the 'beyond' score.
def stepped_score(point_distance, steps, beyond):
    for step_distance, step_score in steps:     # steps: [[metres, score], ...], nearest first
        if point_distance is not None and point_distance <= step_distance:
            return step_score
    return beyond
```

For example, with a 300 m threshold, 150 m scores 0.92, 300 m scores 0.50 and 450 m scores 0.08; beside the destination the score is 0.993, and at 600 m 0.007. A soft threshold therefore needs distances searched to at least twice the threshold, and GHSCI warns if they were not. That is why walking distances are searched to 1,500 m (five times 300 m) and police stations to 45 km.

**Practice.** [`process/subprocesses/_composite_index.py:1590`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1590) `soft_threshold()`, [`process/subprocesses/_composite_index.py:474`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L474) `stepped_score()`, [`process/subprocesses/_composite_index.py:1637`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1637) `prepare()`. Each indicator's `transform` is in [`MX_Mexicali_2025_ULI.yml:1019`](../data/MX_Mexicali_2025_ULI.yml#L1019).

<a id="r11"></a>
## R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)

**Theory.** Indicators come in different units (an access score from 0 to 1, a percentage, a distance in metres). Before they can be combined, each is put on a common scale of *scores*, measured against two fixed values called *goalposts*: a floor (for example, no school within reach) and a target (one at the door). The goalposts are set for each indicator in the configuration, not taken from Mexicali's own values, so that Mexicali, Condesa and every area are scored on one scale, with no reference region. Each indicator's value at a sample point is used after its transform (R10), where it has one.

```python
# Each indicator has a low and a high goalpost, set in the configuration: 0 and 1 for an access score, for example.
low_goalpost, high_goalpost = goalposts[indicator]

# Hold the value within its goalposts: beyond the target earns nothing more, and below the floor costs nothing more.
value = min(max(value, low_goalpost), high_goalpost)

# Where higher is better, the score runs from 70 at the low goalpost to 130 at the high one.
if polarity == 'positive':
    score = 70 + 60 * (value - low_goalpost) / (high_goalpost - low_goalpost)

# Where lower is better (the length of major road within 300 m, say), the scale is reversed: 130 at the low goalpost, 70 at the high one.
else:
    score = 130 - 60 * (value - low_goalpost) / (high_goalpost - low_goalpost)
```

Every indicator's score therefore lies between 70 and 130: 70 at the worse goalpost, 130 at the better one, and 100 at their midpoint (the indicator's *reference*). This is the scale Mazziotta and Pareto calculate on, because the aggregation that follows divides by the mean, which must stay well away from 0. The scores are reported on 0–100 (R12), where 0 is the floor and 100 the target.

**The goalposts** ([`MX_Mexicali_2025_ULI.yml:1019`](../data/MX_Mexicali_2025_ULI.yml#L1019); [Appendix C](C_goalposts.md)) are provisional, pending the team's confirmation:

| Indicators | Low → high goalpost | Basis |
|---|---|---|
| Access within a threshold (soft access scores, R10), access or distance-from within a band (R3), diversity (R4) | 0 → 1 | none within reach → at the door; no kinds present → all of them |
| Natural blue space | 60 → 100 | the project's stepped ladder (R10) |
| GUHVI heat exposure, sensitivity and adaptive capability | 0 → 100 | the sub-index's own scale |
| Vegetation (NDVI) | 0 → 0.3 | judgement: bare or sealed → moderate vegetation, a reachable target for an arid city |
| Major road within 300 m (lower is better) | 0 → 4 km | judgement: none → about the study region's 95th percentile |
| Block perimeter (lower is better) | 400 m → 2 km | judgement: a 100 m block → a superblock |
| Walkability in heat (a rank, R9) | 0 → 1 | the rank's own scale |

Two kinds of indicator are still relative to Mexicali by construction: the three GUHVI sub-indices, which are scaled between the city's lowest and highest values, and walkability, which is a rank within the city. The variant `uli_plain` (R12) scores two indicators differently from the published index, each against goalposts of its own. Walkability without heat attenuation is a sum of three standard scores, and its goalposts are −6 and 6, two standard deviations either side of the mean on each of the three. Daytime thermal comfort, which only this variant scores, has goalposts of 30 and 50 °C (lower is better), the bounds that walkability's heat attenuation uses.

**The parameters file** records each indicator's goalposts as `min` and `max` and its reference (`reference`, their midpoint), with the lowest and highest values observed at the sample points (`inf`, `sup`) for comparison. The index's settings are `scale: '0-100'`, which implies `reference: midpoint` and `clip: true` (holding values within the goalposts).

**Earlier scores.** Until 1 December 2026 the index was relative: each indicator scored 100 at the study region average and moved 60 points across the range of values observed in Mexicali, and scores were reported as points above or below that average. Those scores placed each area within Mexicali; the fixed goalposts place every area against the same targets, so that a score means the same in any place or year. Areas keep almost the same order: in the September results the rank correlation between the two is 0.99 for manzanas and lots.

**Outliers.** The 2019 ULI held extreme values to within 3 standard deviations of the mean (Higgs et al. 2019), because standard scores (R9) have no bounds. That is not needed here: holding values within the goalposts bounds every score (`outliers: none`).

An indicator that does not vary is dropped with a warning. Whether higher or lower is better (its *polarity*) is configured, or inferred from the variable's name.

**Practice.** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:285`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L285) `infer_polarity()`. The goalposts used are written to `MX_Mexicali_2025_ULI_composite_<index>_parameters.yml`, published with this manual ([`data/`](../data/)) and tabulated in [Appendix C](C_goalposts.md), with their basis in [`data/uli_100_goalposts_proposed.csv`](../data/uli_100_goalposts_proposed.csv). Each indicator's skewness, kurtosis and tied share are recorded there too (`distribution`).

<a id="r12"></a>
## R12. Aggregation: domains, shared indicators and the index

**Theory.** The index combines scores with the Mazziotta–Pareto formula: the mean of the scores, less a penalty that grows with how unequal they are. Doing well on some components cannot then wholly make up for doing badly on others. Three terms appear in what follows: *weight*, *share* and *effective weight*. Only the first comes from the published method, and it is 1 throughout:

| | Higgs et al. (2019) | Mazziotta & Pareto (2022) | This index |
|---|---|---|---|
| Structure | 7 indicators, one flat set | any | indicators → 6 domains → index, the same formula at each level |
| Formula | mean − variance ÷ mean, of standard scores | mean − spread × coefficient of variation, both weighted | the same as Mazziotta & Pareto |
| **Weight** | none (all equal) | a weight per component | **1 for every indicator and every domain**: with equal weights the aggregation reduces exactly to the 2019 formula (the normalisation differs, R11) |
| **Share** | – | – | ours, not in either source: an indicator the variable sheet places in several domains counts ½ in each of two, ⅓ in each of three |
| **Effective weight** | – | – | a consequence, not a setting: the share of the index's mean level each indicator ends up with |

Three statistical terms are needed:

- The **mean score** is the weighted average of the scores being combined.
- The **spread** is their weighted standard deviation: how far, typically, the scores lie from their mean (R9).
- The **coefficient of variation** is the spread as a proportion of the mean, so 0.1 means scores typically differ from their mean by a tenth of it.

```python
# The Mazziotta–Pareto formula combines scores into one, with each score counting by its weight.
def mazziotta_pareto(scores, weights):

    # Rescale the weights to add up to 1, so that the mean below is a weighted average.
    total_weight = sum(weights[name] for name in scores)
    relative_weight = {name: weights[name] / total_weight for name in scores}

    # The mean score is the weighted average of the scores.
    mean_score = sum(relative_weight[name] * scores[name] for name in scores)

    # The spread is the weighted standard deviation of the scores around that mean.
    spread = math.sqrt(sum(relative_weight[name] * (scores[name] - mean_score) ** 2
                           for name in scores))

    # The coefficient of variation is the spread as a proportion of the mean.
    coefficient_of_variation = spread / mean_score

    # The penalty for imbalance grows with the square of the spread, so very unequal scores lose much more.
    penalty = spread * coefficient_of_variation

    # The combined score is the mean less the penalty.
    return mean_score - penalty


# In a domain, each indicator counts by its weight (1) times its share (1, or ½ or ⅓ if it is counted in two or three domains).
domain_score = {
    domain: mazziotta_pareto(
        {i: indicator_score[i] for i in members[domain]},
        {i: weight[i] * share[i][domain] for i in members[domain]})
    for domain in scored_domains}

# The index combines the six scored domains the same way, each with a domain weight of 1.
index_score = mazziotta_pareto(domain_score, {domain: 1 for domain in scored_domains})

# Every score, whether an indicator's, a domain's or the index's, is reported on 0–100: 70 becomes 0, and 130 becomes 100.
reported_score = (index_score - 70) / 0.6

# A penalty is the difference between a mean score and a score, so it is divided by 0.6 but not shifted by 70. The reported score is then still the reported mean less the reported penalty.
reported_penalty = index_penalty / 0.6
```

The weight × share of an indicator is 1 in a single domain, and ½ in each of two, so that in all a shared indicator counts no more than an indicator in a single domain. A point is scored only where all of a domain's indicators and all domains have a value (`min_valid`: all).

**Calculating on 0–100 directly.** The reporting step relabels the 70–130 scale and changes nothing else. The same result can be had straight from 0–100 scores, given their weighted mean and spread:

```python
# The penalty on 0–100 is the 70–130 penalty, relabelled to the 0–100 scale.
penalty = 0.6 * spread ** 2 / (70 + 0.6 * mean_score)

# The score is the mean less that penalty.
score_0_100 = mean_score - penalty
```

- **Do not use the 70–130 formula, mean − spread² ÷ mean, directly on 0–100 scores.** It is not the same calculation, and for low scores its penalty becomes enormous.
- **Bounds.** With values held within the goalposts the score stays within 0–100, because the squared spread can be at most mean × (100 − mean). It is 100 only when every input is 100, and 0 only when every input is 0. It equals the mean when the inputs are balanced (no spread).

The domains count equally, so an indicator in a domain with few members counts for more in the index than one in a crowded domain. An indicator's **effective weight** is its share of the index's mean level:

```python
# An indicator's effective weight adds up, over each domain it is in, its relative weight there times that domain's relative weight in the index.
effective_weight[i] = sum(
    (domain_weight[domain] / sum(domain_weight.values()))
    * (weight[i] * share[i][domain]
       / sum(weight[j] * share[j][domain] for j in members[domain]))
    for domain in domains_of[i])
```

For Mexicali these range from 1.7% to 6.2%. Effective weights describe the mean level only: the penalty depends on the values.

**Custom weights on the dashboard.** The settings panel multiplies these weights for any domain and any indicator, in nine steps from 0 (set aside) to 4: 0, ⅓, ½, ⅔, 1, 1½, 2, 3 and 4. An indicator's multiplier scales each of its shares alike. In the browser the index is then recalculated by the same formula, but from each area's average indicator scores (the *index of averages*), whereas published scores are the *average of the indices* of an area's sample points ([R13](#r13)). Even at equal weights the two differ a little, because averaging over an area evens out some of the imbalance the penalty would otherwise see. In the December results, on the 0–100 scale, the index of averages is higher by a median of 0.8 points for manzanas and 0.0 for Condesa lots, rising to 2.1 for AGEBs. The dashboard therefore labels a weighted score as exploratory. [R15](#r15) turns this into a recalculation that is exact by construction.

**Practice.** [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:891`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L891) `share_of()`, [`process/subprocesses/_composite_index.py:1165`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1165) `effective_weights()`; in the dashboard, `ampi()` in `dashboard/js/uli.js`.

**Variants.** `uli_plain` replaces attenuated walkability with walkability alone and activates thermal comfort as an ambient environment indicator, with the goalposts given in R11 ([`process/subprocesses/_composite_index.py:965`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L965) `expand_variants()`).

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
## R14. Fixed goalposts and recalculating a scenario

Because the goalposts are fixed (R11), every score is on the same scale: a scenario scored against them can be compared directly with the baseline, and a change in one place moves no other place's score. To recalculate a sample point after a change, for example a new park, a shaded street or a new school:

```python
# Read the goalposts, polarities, weights and shares from the parameters file.
parameters = yaml.safe_load(open('MX_Mexicali_2025_ULI_composite_uli_parameters.yml'))
indicators = parameters['indicators']


# Score one indicator from the point's newly measured value, against its goalposts (R10, R11), on the 70–130 scale.
def indicator_score(indicator, measured_value):
    settings = indicators[indicator]

    # Apply the indicator's transform (R10): a soft threshold, a stepped ladder, or none.
    value = transform(settings['transform'], measured_value)

    # Hold the value within the goalposts.
    value = min(max(value, settings['min']), settings['max'])

    # Place it between the goalposts, from 70 to 130, reversed where lower is better.
    position = 60 * (value - settings['min']) / (settings['max'] - settings['min'])
    return 70 + position if settings['polarity'] == 'positive' else 130 - position


# Score every indicator at the point.
scores = {i: indicator_score(i, measured[i]) for i in indicators}

# Combine each domain's indicators by R12, each counting by its weight times its share of that domain.
domain_score = {
    domain: mazziotta_pareto(
        {i: scores[i] for i in indicators if domain in indicators[i]['domains']},
        {i: indicators[i]['weight'] * indicators[i]['domains'][domain]
         for i in indicators if domain in indicators[i]['domains']})
    for domain in parameters['domains']}

# Combine the domains by R12 with their weights, and report on 0–100.
uli = (mazziotta_pareto(domain_score, parameters['domains']) - 70) / 0.6
```

`mazziotta_pareto()` is the function given in [R12](#r12); `transform()` applies the soft threshold or stepped ladder of [R10](#r10).

Then average to areas as in R13. A useful check of a re-implementation: re-scoring the baseline's measured values against these goalposts should reproduce the published `sp_index_uli` (this manual has not run that check, which needs the sample point tables in the database). GHSCI does this with `r.composite_index()`. Passing a parameters file as `goalposts=` holds the goalposts as they were recorded, even if the configuration later changes them ([`process/subprocesses/_composite_index.py:1948`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1948) `load_goalposts()`). Changing the goalposts changes every score, so once the team has confirmed them they should be published and then kept.

What changes when:

- **A destination** (shop, school, stop): recompute its distances (R2), diversity counts (R4) and walkability's daily living score (R9) near it.
- **Shade, vegetation or materials:** the linked UTCI and NDVI of the areas affected (R7), then walkability's attenuation (R9).
- **Streets or crossings:** the network, hence every distance near the change (R2), intersection density (R9) and, for cycling, LTS (R6).
- **New residents:** population density (R9) and population weights in areas (R13).

For recalculating small areas with user weights, as an interactive planning tool needs, see [R15](#r15).

<a id="r15"></a>
## R15. Recalculating small areas with user weights

*For the Reimagina Urbano tool, which recalculates manzanas and lots with weights the user chooses. The goalposts (R11) are provisional until the team confirms them. A note for the funders sets out the reasoning for the 0–100 scale: [`docs/notes/uli_0_100_scale_and_weights_en.md`](../../notes/uli_0_100_scale_and_weights_en.md).*

**Theory.** The published index scores sample points and averages them to areas (R11–R13). A planning tool instead needs to rescore a manzana or lot quickly, from that area's averages, with the user's own domain weights. Because the goalposts are fixed, it can: the steps are those of R11 and R12, with two differences, marked below. Here `value` is an area's average value of an indicator.

```python
# Step 1 (R11). Hold the area's average value within the goalposts, and score it from 70 to 130, reversing the scale where lower is better.
value = min(max(value, low_goalpost), high_goalpost)
position = 60 * (value - low_goalpost) / (high_goalpost - low_goalpost)
score = 70 + position if polarity == 'positive' else 130 - position

# Step 2 (R12). Combine each domain's indicator scores, each counting by its weight times its share.
domain_score = mazziotta_pareto(indicator_scores_in_domain, weight_times_share)

# Step 3 (R12, with the first difference). Combine the domain scores with the user's domain weights, 1 unless the user changes them.
index_score = mazziotta_pareto(domain_score, user_domain_weight)

# Step 4 (R12). Report every score, whether an indicator's, a domain's or the index's, on 0–100: 70 becomes 0, and 130 becomes 100.
reported_score = (score - 70) / 0.6
```

The second difference is that the area is scored from its averages (the *index of averages*), where the published score averages its sample points' indices (R13).

**User weights** apply to the six domains only, as the AARP Livability Index's sliders apply to its categories:

- Only their ratios matter, and 0 removes a domain.
- They enter both the mean and the spread, so a down-weighted weak domain also adds less to the penalty (Mazziotta & Pareto 2022).
- Indicator weights stay at 1 × share, so that the index keeps its meaning while users express their priorities.
- The default, equal domains, is the published index; a weighted result is the user's own view.

**Small areas and regions.**

- **A small area** (manzana or lot) is scored from the averages of its indicators *as scored*. For example, use the average soft-threshold access to a school ([R10](#r10)), not the average distance to one. Step 1 is a straight-line function of the value within the goalposts, so these averages give exactly the area's average indicator score.
- **A larger area** (AGEB, subdivision, Condesa, Mexicali) is the population-weighted mean of its small areas' scores ([R13](#r13)).
- **Why not score a whole region's averages directly?** Averaging over a large area evens out imbalances before the penalty sees them. In the September results that flatters Mexicali by 4.3 points and Condesa by 1.9.
- **A scenario** changes an area's averages and repeats steps 1–4. The goalposts are fixed, so no other area moves, and the baseline is scored the same way.
- **Sensitivity.** Varying each of the three goalposts set by judgement (R11) moves the study region's score by at most 1.2 points; doubling or removing one domain's weight moves it by up to about 4.

**Worked example: a median manzana** (`0200200010184042`; equal domain weights). Safety and protection, from its indicators:

| Indicator | Area average | Low → high goalpost | Better when | Score (0–100) | Share |
|---|---|---|---|---|---|
| Major road within 300 m | 1,983 m | 0 → 4,000 | lower | 50.4 | ½ |
| Block perimeter | 547 m | 400 → 2,000 | lower | 90.8 | ⅓ |
| Police station within 2 km (soft) | 0.909 | 0 → 1 | higher | 90.9 | ⅓ |
| Fire station within 3 km (soft) | 0.961 | 0 → 1 | higher | 96.1 | ⅓ |
| Low-stress cycling to food within 1.5 km (soft) | 0.940 | 0 → 1 | higher | 94.0 | ⅓ |

Every weight is 1, so each indicator counts by its share. The mean score is 81.3 and the spread (weighted standard deviation) 19.0, so the penalty is 0.6 × 19.0² ÷ (70 + 0.6 × 81.3) = 1.8, and the domain scores **79.5**. The index, from the six domains:

| Domain | Mean score | Spread | Penalty | Score |
|---|---|---|---|---|
| Ambient environment | 23.8 | 18.5 | 2.4 | 21.4 |
| Built environment | 49.6 | 38.6 | 9.0 | 40.6 |
| Economic development | 53.1 | 43.7 | 11.3 | 41.8 |
| Mobility and transport | 53.1 | 40.0 | 9.4 | 43.7 |
| Safety and protection | 81.3 | 19.0 | 1.8 | 79.5 |
| Social infrastructure | 36.8 | 29.4 | 5.6 | 31.2 |
| **Index** (equal weights) | 43.0 | 18.0 | 2.0 | **41.0** |
| **Index** (safety × 2) | 48.2 | 21.0 | 2.7 | **45.6** |

On the earlier relative scale (R11), this manzana scored +1.0: one point above the study region average.

**A reference implementation:**

```python
# Step 1: score one indicator on 0–100 from an area's average value and the indicator's two goalposts.
def indicator_score(value, low_goalpost, high_goalpost, polarity):

    # Hold the value within the goalposts.
    value = min(max(value, low_goalpost), high_goalpost)

    # Place it between the goalposts, 0 at the low one and 100 at the high one.
    score = 100 * (value - low_goalpost) / (high_goalpost - low_goalpost)

    # Where lower is better, reverse the scale.
    return score if polarity == 'positive' else 100 - score


# Steps 2 to 4: combine 0–100 scores by the Mazziotta–Pareto formula, relabelled to 0–100.
def mazziotta_pareto_100(scores, weights):

    # Leave out anything weighted 0, and rescale the other weights to add up to 1.
    total_weight = sum(weight for weight in weights.values() if weight > 0)
    relative_weight = {name: weight / total_weight
                       for name, weight in weights.items() if weight > 0}

    # The mean score is the weighted average of the scores.
    mean_score = sum(relative_weight[name] * scores[name] for name in relative_weight)

    # The squared spread is the weighted average squared distance of the scores from their mean.
    spread_squared = sum(relative_weight[name] * (scores[name] - mean_score) ** 2
                         for name in relative_weight)

    # The score is the mean less the penalty for imbalance.
    return mean_score - 0.6 * spread_squared / (70 + 0.6 * mean_score)


# The whole index for one area, with optional user weights for the domains.
def uli_100(area_average, goalposts, parameters, domain_weights=None):
    """area_average: {indicator: the area's average value};
    goalposts: {indicator: (low goalpost, high goalpost)};
    parameters: the parameters file (polarity, and shares under 'domains')."""
    indicators = parameters['indicators']

    # Score every indicator.
    scores = {i: indicator_score(area_average[i], *goalposts[i], indicators[i]['polarity'])
              for i in indicators}

    # Combine each domain's indicators, each counting by its weight times its share of that domain.
    domain_score = {
        domain: mazziotta_pareto_100(
            {i: scores[i] for i in indicators if domain in indicators[i]['domains']},
            {i: indicators[i]['weight'] * indicators[i]['domains'][domain]
             for i in indicators if domain in indicators[i]['domains']})
        for domain in parameters['domains']}

    # Combine the domains with the user's weights, 1 for any domain not given one.
    weights = {domain: (domain_weights or {}).get(domain, 1.0) for domain in domain_score}
    return mazziotta_pareto_100(domain_score, weights), domain_score
```

**Checking an implementation.** [`data/uli_100_test_vectors.csv`](../data/uli_100_test_vectors.csv) holds eight areas: Mexicali, Condesa, and the 10th, 50th and 90th percentile manzanas and Condesa lots. For each it gives:

- each indicator's area average (`x__<id>`) and 0–100 score (`s100__<id>`);
- each domain's score (`<domain>_100`) and the index (`uli_100`);
- the index with each domain doubled (`_x2`) and removed (`_off`).

An implementation should reproduce them to rounding. The two region rows score each region's own averages, to check the formula. Recalculated this way from the September results, Mexicali and Condesa, as the population-weighted means of their small areas, score 41.6 and 19.7. The published scores, averaged from sample points (R13), are 41.4 for Mexicali and 19.7 for Condesa, so the two methods agree to within 0.2 points.

**Practice.** In the dashboard, `ampi()` in `dashboard/js/uli.js`. The prototype [`build/manual/scale_0_100.py`](../../../build/manual/scale_0_100.py) recovers each area's averages from its published September scores (exact on the 100 m grid), and re-scores them as above; it reproduces the dashboard's `ampi()` to six decimals. GHSCI scores the published index at sample points in the same way, since the configuration sets `scale: '0-100'` and gives every indicator `goalposts` (R11): [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`. Scored by GHSCI, the eight test areas match the test vectors to within 0.00003 (`build/_work/scale_0_100/check_ghsci_scale.py`).
