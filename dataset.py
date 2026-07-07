import csv
import random
import math
import argparse

def clamp(v, min_v, max_v):
    return max(min_v, min(max_v, v))

def generate_dataset(num_records=5000, output_file='crop_yield_dataset.csv'):
    # configuration compatible with predict.html logic
    crops = ['wheat', 'rice', 'corn', 'soybean', 'potato', 'tomato', 'cotton']
    soil_types = ['loam', 'sandy', 'clay', 'silty', 'peaty', 'chalky']
    
    # Base yield per crop (tonnes/ha)
    base_by_crop = {
        "wheat": 3.5,
        "rice": 4.2,
        "corn": 5.8,
        "soybean": 2.8,
        "potato": 20,
        "tomato": 35,
        "cotton": 2.2
    }

    # Soil type factors
    soil_type_factors = {
        'loam': 1.1,
        'silty': 1.05,
        'clay': 0.95,
        'sandy': 0.9,
        'peaty': 0.95,
        'chalky': 0.9
    }
    
    # Mock location data to make it look realistic
    districts = ['Mysuru', 'Mandya', 'Hassan', 'Tumakuru', 'Raichur', 'Bellary']
    
    print(f"Generating {num_records} records...")
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # Header matching form fields and result
        writer.writerow([
            'District', 'Latitude', 'Longitude', 'Crop_Type', 'Soil_Type', 
            'Soil_pH', 'Soil_Moisture', 'Fertilizer_kg_ha', 'Rainfall_mm', 
            'Temperature_C', 'Predicted_Yield_t_ha'
        ])
        
        for _ in range(num_records):
            # 1. Random Inputs
            district = random.choice(districts)
            # Random lat/lon within approximate Karnataka region
            lat = round(random.uniform(11.5, 18.5), 4)
            lon = round(random.uniform(74.0, 78.5), 4)
            
            crop = random.choice(crops)
            soil = random.choice(soil_types)
            
            # Realistic ranges
            ph = round(random.uniform(4.0, 9.0), 1)
            moisture = round(random.uniform(20, 90), 1)
            fertilizer = round(random.uniform(50, 300), 0)
            rainfall = round(random.uniform(400, 2500), 0)
            temp = round(random.uniform(15, 40), 1)
            
            # 2. Logic (mirrors predict.html JS logic)
            base = base_by_crop.get(crop, 3)
            
            # pH Factor: peak at 6.5, width 2.2
            ph_factor = max(0.6, 1 - ((ph - 6.5) / 2.2) ** 2)
            
            # Fertilizer Factor: S-curve
            fert_factor_raw = 0.7 + 0.55 * (1 - math.exp(-fertilizer / 180))
            fert_factor = min(1.25, max(0.6, fert_factor_raw))
            
            # Rainfall Factor: peak at 900mm
            rain_factor = max(0.6, 1 - abs(rainfall - 900) / 2200)
            
            # Temperature Factor
            if temp < 15:
                temp_factor = 0.85
            elif temp > 35:
                temp_factor = 0.8
            elif 18 <= temp <= 30:
                temp_factor = 1.0
            else:
                temp_factor = 0.93
                
            # Moisture Factor: peak at 55%
            mst_factor = max(0.6, 1 - abs(moisture - 55) / 80)
            
            # Soil Type Factor
            st_factor = soil_type_factors.get(soil, 1.0)
            
            # 3. Calculate Yield with some randomness (noise)
            # pure model value
            predicted_yield = base * ph_factor * fert_factor * rain_factor * temp_factor * mst_factor * st_factor
            
            # Add +/- 10% noise to simulate real-world variance
            noise = random.uniform(0.9, 1.1)
            final_yield = round(predicted_yield * noise, 2)
            
            writer.writerow([
                district, lat, lon, crop, soil, 
                ph, moisture, fertilizer, rainfall, 
                temp, final_yield
            ])
            
    print(f"Success! Dataset saved to {output_file}")

if __name__ == "__main__":
    generate_dataset()
