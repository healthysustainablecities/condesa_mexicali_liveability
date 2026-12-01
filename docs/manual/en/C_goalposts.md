# Appendix C. Goalposts and weights

Goalposts and effective weights of each index, as the analysis wrote them (`data/`). Goalposts are on the scale scored: the soft access score (0 to 1) where there is a threshold, the ladder where there is one, otherwise the value as measured. Goalposts are fixed, set in the configuration, and provisional until the team confirms them: min scores 0 and max 100 where higher is better (the reverse where lower is better), and the reference is their midpoint, which scores 50. The observed range (the lowest and highest values over the sample points) is given for comparison (R11).

## `uli`

Goalposts resolved on 2026-12-01 from 154,239 sample points; method `ampi`, centre 100.

| Indicator | Variable | Domains (share of weight) | Scored as | min · reference · max | Effective weight |
|---|---|---|---|---|---|
| [Heat exposure (GUHVI)](entries/heat_exposure.md) | `sp_urban_heat_exposure_index` | Ambient environment | as measured | 0 · 50 · 100 | 2.8% |
| [Heat sensitivity (GUHVI)](entries/heat_sensitivity.md) | `sp_urban_heat_sensitivity_index` | Ambient environment | as measured | 0 · 50 · 100 | 2.8% |
| [Heat adaptive capability (GUHVI)](entries/adaptive_capability.md) | `sp_urban_heat_adaptive_capability_index` | Ambient environment | as measured | 0 · 50 · 100 | 2.8% |
| [Natural blue space nearby](entries/blue_space.md) | `sp_walk_nearest_node_blue_space` | Ambient environment | stepped ladder | 60.0 · 80.0 · 100.0 | 2.8% |
| [Vegetation cover (NDVI)](entries/vegetation.md) | `sp_ext_ndvi` | Ambient environment (50%), Built environment (50%) | as measured | 0.000 · 0.150 · 0.300 | 4.0% |
| [Parks within 300 m](entries/parks.md) | `sp_walk_nearest_node_public_open_space_any` | Ambient environment (50%), Built environment (50%) | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 4.0% |
| [Large public green space within 500 m](entries/lpugs.md) | `sp_access_large_public_green_space_score` | Ambient environment (50%), Built environment (50%) | as measured | 0.000 · 0.500 · 1.000 | 4.0% |
| [Proximity to major roads](entries/major_roads.md) | `sp_ext_major_road_length_300m` | Ambient environment (50%), Safety and protection (50%) | as measured | 0 · 2,000 · 4,000 | 5.9% |
| [Walkability (300 m), attenuated by thermal comfort](entries/walkability.md) | `sp_walk_idx_300_tm` | Built environment (33%), Mobility and transport (33%), Social infrastructure (33%) | as measured | 0.000 · 0.500 · 1.000 | 3.7% |
| [Block size (perimeter)](entries/block_size.md) | `sp_ext_block_perimeter_m` | Built environment (33%), Mobility and transport (33%), Safety and protection (33%) | as measured | 400 · 1,200 · 2,000 | 6.2% |
| [Police station within 2 km](entries/police_2km.md) | `sp_euclid_dist_imip_police_station` | Safety and protection (33%), Mobility and transport (33%), Built environment (33%) | soft access, 2,000 m threshold | 0.000 · 0.500 · 1.000 | 6.2% |
| [Fire station within 3 km](entries/fire_3km.md) | `sp_euclid_dist_imip_fire_station` | Safety and protection (33%), Mobility and transport (33%), Built environment (33%) | soft access, 3,000 m threshold | 0.000 · 0.500 · 1.000 | 6.2% |
| [Food within 1.5 km by low-stress cycling](entries/cycle_low_stress_food.md) | `sp_cycle_safe_nearest_node_fresh_food_pooled` | Safety and protection (33%), Mobility and transport (33%), Built environment (33%) | soft access, 1,500 m threshold | 0.000 · 0.500 · 1.000 | 6.2% |
| [Public transport within 300 m](entries/public_transport.md) | `sp_walk_nearest_node_pt_any` | Mobility and transport | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 4.2% |
| [Fresh food within 300 m](entries/fresh_food.md) | `sp_walk_nearest_node_denue_fresh_food` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 3.6% |
| [Fresh food diversity within 500 m](entries/div_fresh_food_500m.md) | `sp_walk_diversity_fresh_food_500m` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | as measured | 0.000 · 0.500 · 1.000 | 3.6% |
| [Convenience stores within 300 m](entries/convenience.md) | `sp_walk_nearest_node_denue_food_retail` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 3.6% |
| [250 m or more from petrol stations](entries/petrol_250m.md) | `sp_walk_beyond_denue_petrol_station_250m` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | as measured | 0.000 · 0.500 · 1.000 | 3.6% |
| [Primary schools within 300 m](entries/primary_school.md) | `sp_walk_nearest_node_denue_primary_school` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Education diversity within 500 m](entries/div_education_500m.md) | `sp_walk_diversity_education_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Primary healthcare within 300 m](entries/primary_healthcare.md) | `sp_walk_nearest_node_denue_primary_healthcare` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Health service diversity within 500 m](entries/div_health_500m.md) | `sp_walk_diversity_health_care_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Care services within 300 m](entries/care_support.md) | `sp_walk_nearest_node_denue_care_support` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Care service diversity within 500 m](entries/div_care_500m.md) | `sp_walk_diversity_care_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Community, culture and recreation within 300 m](entries/ccr_any.md) | `sp_walk_nearest_node_denue_ccr_any` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Community, culture and recreation diversity within 500 m](entries/div_ccr_500m.md) | `sp_walk_diversity_community_culture_recreation_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Manufacturing within 1 km](entries/manufacturing_1000m.md) | `sp_walk_access_denue_manufacturing_1000m` | Economic development | as measured | 0.000 · 0.500 · 1.000 | 5.0% |
| [Job diversity](entries/job_diversity.md) | `sp_ext_economic_sector_diversity` | Economic development | as measured | 0.000 · 0.500 · 1.000 | 5.0% |

## `uli_plain`

Goalposts resolved on 2026-12-01 from 154,239 sample points; method `ampi`, centre 100.

| Indicator | Variable | Domains (share of weight) | Scored as | min · reference · max | Effective weight |
|---|---|---|---|---|---|
| [Heat exposure (GUHVI)](entries/heat_exposure.md) | `sp_urban_heat_exposure_index` | Ambient environment | as measured | 0 · 50 · 100 | 2.4% |
| [Heat sensitivity (GUHVI)](entries/heat_sensitivity.md) | `sp_urban_heat_sensitivity_index` | Ambient environment | as measured | 0 · 50 · 100 | 2.4% |
| [Heat adaptive capability (GUHVI)](entries/adaptive_capability.md) | `sp_urban_heat_adaptive_capability_index` | Ambient environment | as measured | 0 · 50 · 100 | 2.4% |
| [Daytime thermal comfort](entries/thermal_comfort.md) | `sp_utci_day_mean` | Ambient environment | as measured | 30.0 · 40.0 · 50.0 | 2.4% |
| [Natural blue space nearby](entries/blue_space.md) | `sp_walk_nearest_node_blue_space` | Ambient environment | stepped ladder | 60.0 · 80.0 · 100.0 | 2.4% |
| [Vegetation cover (NDVI)](entries/vegetation.md) | `sp_ext_ndvi` | Ambient environment (50%), Built environment (50%) | as measured | 0.000 · 0.150 · 0.300 | 3.8% |
| [Parks within 300 m](entries/parks.md) | `sp_walk_nearest_node_public_open_space_any` | Ambient environment (50%), Built environment (50%) | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 3.8% |
| [Large public green space within 500 m](entries/lpugs.md) | `sp_access_large_public_green_space_score` | Ambient environment (50%), Built environment (50%) | as measured | 0.000 · 0.500 · 1.000 | 3.8% |
| [Proximity to major roads](entries/major_roads.md) | `sp_ext_major_road_length_300m` | Ambient environment (50%), Safety and protection (50%) | as measured | 0 · 2,000 · 4,000 | 5.7% |
| [Walkability (300 m), attenuated by thermal comfort](entries/walkability.md) | `sp_walk_idx_300` | Built environment (33%), Mobility and transport (33%), Social infrastructure (33%) | as measured | −6.0 · 0.0 · 6.0 | 3.7% |
| [Block size (perimeter)](entries/block_size.md) | `sp_ext_block_perimeter_m` | Built environment (33%), Mobility and transport (33%), Safety and protection (33%) | as measured | 400 · 1,200 · 2,000 | 6.2% |
| [Police station within 2 km](entries/police_2km.md) | `sp_euclid_dist_imip_police_station` | Safety and protection (33%), Mobility and transport (33%), Built environment (33%) | soft access, 2,000 m threshold | 0.000 · 0.500 · 1.000 | 6.2% |
| [Fire station within 3 km](entries/fire_3km.md) | `sp_euclid_dist_imip_fire_station` | Safety and protection (33%), Mobility and transport (33%), Built environment (33%) | soft access, 3,000 m threshold | 0.000 · 0.500 · 1.000 | 6.2% |
| [Food within 1.5 km by low-stress cycling](entries/cycle_low_stress_food.md) | `sp_cycle_safe_nearest_node_fresh_food_pooled` | Safety and protection (33%), Mobility and transport (33%), Built environment (33%) | soft access, 1,500 m threshold | 0.000 · 0.500 · 1.000 | 6.2% |
| [Public transport within 300 m](entries/public_transport.md) | `sp_walk_nearest_node_pt_any` | Mobility and transport | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 4.2% |
| [Fresh food within 300 m](entries/fresh_food.md) | `sp_walk_nearest_node_denue_fresh_food` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 3.6% |
| [Fresh food diversity within 500 m](entries/div_fresh_food_500m.md) | `sp_walk_diversity_fresh_food_500m` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | as measured | 0.000 · 0.500 · 1.000 | 3.6% |
| [Convenience stores within 300 m](entries/convenience.md) | `sp_walk_nearest_node_denue_food_retail` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 3.6% |
| [250 m or more from petrol stations](entries/petrol_250m.md) | `sp_walk_beyond_denue_petrol_station_250m` | Social infrastructure (33%), Mobility and transport (33%), Economic development (33%) | as measured | 0.000 · 0.500 · 1.000 | 3.6% |
| [Primary schools within 300 m](entries/primary_school.md) | `sp_walk_nearest_node_denue_primary_school` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Education diversity within 500 m](entries/div_education_500m.md) | `sp_walk_diversity_education_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Primary healthcare within 300 m](entries/primary_healthcare.md) | `sp_walk_nearest_node_denue_primary_healthcare` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Health service diversity within 500 m](entries/div_health_500m.md) | `sp_walk_diversity_health_care_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Care services within 300 m](entries/care_support.md) | `sp_walk_nearest_node_denue_care_support` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Care service diversity within 500 m](entries/div_care_500m.md) | `sp_walk_diversity_care_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Community, culture and recreation within 300 m](entries/ccr_any.md) | `sp_walk_nearest_node_denue_ccr_any` | Social infrastructure | soft access, 300 m threshold | 0.000 · 0.500 · 1.000 | 1.7% |
| [Community, culture and recreation diversity within 500 m](entries/div_ccr_500m.md) | `sp_walk_diversity_community_culture_recreation_500m` | Social infrastructure | as measured | 0.000 · 0.500 · 1.000 | 1.7% |
| [Manufacturing within 1 km](entries/manufacturing_1000m.md) | `sp_walk_access_denue_manufacturing_1000m` | Economic development | as measured | 0.000 · 0.500 · 1.000 | 5.0% |
| [Job diversity](entries/job_diversity.md) | `sp_ext_economic_sector_diversity` | Economic development | as measured | 0.000 · 0.500 · 1.000 | 5.0% |
