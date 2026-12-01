# Recovery of area averages
- region: vegetation vs ext_ndvi: max |diff| 0.0137, median 0.00685
- region: block_size vs ext_block_perimeter_m: max |diff| 21.1, median 10.6
- region: major_roads vs ext_major_road_length_300m: max |diff| 158, median 79.2
- region: closed form vs relabelled, max |diff| 7.11e-15
- agebs: vegetation vs ext_ndvi: max |diff| 0.115, median 0.00304
- agebs: block_size vs ext_block_perimeter_m: max |diff| 2.3e+03, median 105
- agebs: major_roads vs ext_major_road_length_300m: max |diff| 2.7e+04, median 4.37e+03
- agebs: closed form vs relabelled, max |diff| 4.97e-14
- manzanas: vegetation vs ext_ndvi: max |diff| 0.421, median 0.0121
- manzanas: block_size vs ext_block_perimeter_m: max |diff| 4.14e+03, median 86.7
- manzanas: major_roads vs ext_major_road_length_300m: max |diff| 1.21e+04, median 146
- manzanas: closed form vs relabelled, max |diff| 6.39e-14
- grid_100m: vegetation vs ext_ndvi: max |diff| 2.22e-16, median 4.16e-17
- grid_100m: block_size vs ext_block_perimeter_m: max |diff| 1.82e-12, median 5.68e-13
- grid_100m: major_roads vs ext_major_road_length_300m: max |diff| 1.82e-12, median 4.55e-13
- grid_100m: closed form vs relabelled, max |diff| 6.39e-14
- condesa_fraccionamientos: vegetation vs ext_ndvi: max |diff| 0.0856, median 0.00489
- condesa_fraccionamientos: block_size vs ext_block_perimeter_m: max |diff| 460, median 113
- condesa_fraccionamientos: major_roads vs ext_major_road_length_300m: max |diff| 1.24e+03, median 286
- condesa_fraccionamientos: closed form vs relabelled, max |diff| 2.13e-14
- condesa_lotes: vegetation vs ext_ndvi: max |diff| 0.252, median 0.0172
- condesa_lotes: block_size vs ext_block_perimeter_m: max |diff| 1.8e+03, median 227
- condesa_lotes: major_roads vs ext_major_road_length_300m: max |diff| 2e+03, median 4.55e-13
- condesa_lotes: closed form vs relabelled, max |diff| 4.97e-14

# Index of averages vs published average of point indices
- region: n=2, median +1.73, P5-P95 +1.23 to +2.24, Spearman 1.000
- agebs: n=436, median +1.02, P5-P95 +0.33 to +1.81, Spearman 0.997
- manzanas: n=14145, median +0.38, P5-P95 +0.03 to +0.99, Spearman 0.999
- grid_100m: n=18294, median +0.06, P5-P95 +0.00 to +0.64, Spearman 0.999
- condesa_fraccionamientos: n=37, median +0.20, P5-P95 -0.06 to +0.57, Spearman 0.997
- condesa_lotes: n=12186, median +0.00, P5-P95 +0.00 to +0.25, Spearman 0.999

# Region scores
- Study region (grid, population weighted): published +1.0; index of averages +1.1; 0-100 41.6; absolute walkability 41.7
- Condesa (lots, equal weights): published -13.8; index of averages -13.8; 0-100 19.7; absolute walkability 18.5
- Mexicali (index of region averages): published +1.0; index of averages +3.3; 0-100 45.9
- Condesa (index of region averages): published -13.8; index of averages -12.6; 0-100 21.6

# Domains on 0-100
- Study region (grid, population weighted): ambient_environment 30.5, built_environment 39.4, economic_development 56.9, mobility_transport 42.8, safety 64.0, social_infrastructure 27.6
- Condesa (lots, equal weights): ambient_environment 37.3, built_environment 10.7, economic_development 29.3, mobility_transport 15.2, safety 28.5, social_infrastructure 4.0
- Mexicali (index of region averages): ambient_environment 33.2, built_environment 42.9, economic_development 60.8, mobility_transport 45.9, safety 67.2, social_infrastructure 31.6
- Condesa (index of region averages): ambient_environment 39.1, built_environment 12.3, economic_development 32.3, mobility_transport 16.9, safety 30.0, social_infrastructure 5.0

# Indicators on 0-100 (population-weighted study region; Condesa)
- heat_exposure: 52.9; 66.7
- heat_sensitivity: 33.9; 66.2
- adaptive_capability: 22.6; 15.0
- blue_space: 35.9; 55.3
- vegetation: 26.6; 20.7
- parks: 36.0; 13.6
- lpugs: 8.2; 0.0
- major_roads: 51.4; 85.6
- walkability: 41.5; 11.9
- block_size: 84.1; 81.7
- police_2km: 74.1; 1.4
- fire_3km: 68.9; 0.6
- cycle_low_stress_food: 72.6; 9.4
- public_transport: 6.1; 0.0
- fresh_food: 49.2; 23.7
- div_fresh_food_500m: 37.0; 10.9
- convenience: 80.8; 60.6
- petrol_250m: 92.2; 100.0
- primary_school: 24.1; 2.4
- div_education_500m: 36.4; 3.7
- primary_healthcare: 19.1; 0.0
- div_health_500m: 43.2; 4.5
- care_support: 22.8; 0.4
- div_care_500m: 8.8; 0.0
- ccr_any: 52.6; 1.6
- div_ccr_500m: 21.8; 0.0
- manufacturing_1000m: 99.4; 62.7
- job_diversity: 32.6; 3.0

# Distribution of 0-100 scores by area
- manzanas: P5 22.1, P25 32.5, median 41.0, P75 47.5, P95 55.2 (min 11.2, max 69.1)
  Spearman with the published relative score: 0.989
- condesa_lotes: P5 11.5, P25 14.7, median 20.7, P75 23.3, P95 27.8 (min 7.6, max 35.6)
  Spearman with the published relative score: 0.994
- grid_100m: P5 18.0, P25 27.6, median 37.1, P75 45.2, P95 54.2 (min 7.6, max 71.6)
  Spearman with the published relative score: 0.987
- agebs: P5 23.5, P25 32.6, median 41.0, P75 47.8, P95 52.8 (min 14.0, max 60.2)
  Spearman with the published relative score: 0.989
