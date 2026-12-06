# Dataset

- File: `crop_suitability_corrected_40_crops.csv`
- Source/provider: Unknown; the source was not documented with the supplied dataset.
- Rows after cleaning: 7380
- Crop classes: 41

The filename says “40 crops,” but the dataset contains 41 unique crop labels.

## Columns

| Column | Meaning | Unit |
|---|---|---|
| `N_mg_kg` | Soil nitrogen | mg/kg |
| `P_mg_kg` | Soil phosphorus | mg/kg |
| `K_mg_kg` | Soil potassium | mg/kg |
| `temperature_C` | Temperature | °C |
| `humidity_pct` | Relative humidity | % |
| `pH` | Soil acidity or alkalinity | pH |
| `rainfall_mm_growing_season` | Rainfall during growing season | mm |
| `soil_moisture_pct` | Soil moisture | % |
| `organic_carbon_pct` | Soil organic carbon | % |
| `electrical_conductivity_dS_m` | Soil electrical conductivity | dS/m |
| `soil_type` | Soil category | Category |
| `irrigation` | Irrigation category | Category |
| `season` | Growing season | Category |
| `crop_label` | Crop label predicted by the model | Category |

## Cleaning

The notebook checked the required columns, converted numeric fields, normalized category text, and removed rows with missing or invalid required values.

- Rows before cleaning: 7380
- Rows after cleaning: 7380
- Rows removed: 0