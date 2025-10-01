# Max thrust conditions and constants
max_fuel_flow_L_min = 0.55      # Fuel flow at max thrust of 200 N (L/min)
fuel_density = 800              # Jet-A1 density in g/L
runtime_min = 5                 # Desired max thrust duration (minutes)
dry_weight_kg = 1.78            # Engine dry weight in kg
safety_factor = 1.2             # 20% weight margin

# Convert runtime to seconds
runtime_s = runtime_min * 60

# Convert fuel flow to g/s
fuel_flow_g_s = (max_fuel_flow_L_min * fuel_density) / 60  # g/s

# Total fuel mass in grams
fuel_mass_g = fuel_flow_g_s * runtime_s

# Fuel system weight (15% of fuel mass), converted to kg
fuel_system_weight_kg = (fuel_mass_g * 0.15) / 1000

# Total weight = dry engine + fuel + fuel system
total_weight_kg = dry_weight_kg + (fuel_mass_g / 1000) + fuel_system_weight_kg

# Apply safety factor
total_weight_with_margin = total_weight_kg * safety_factor

# Output
print(f"Total weight at max thrust for {runtime_min} min (with safety factor): {total_weight_with_margin:.2f} kg")
