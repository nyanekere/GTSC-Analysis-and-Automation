import math

# Inputs
thrust_N = 250             # Total thrust from engine [N]
engine_weight_N = 22.35    # Optional vertical load (weight) [N]
num_bolts = 4              # Total number of mounting bolts
bolt_diameter_mm = 3       # M5 bolt
rail_material = "6061-T6 Aluminum"

# Material Properties
# Shear and bearing strengths (in MPa)
bolt_shear_allow_MPa = 759                 # For steel (grade 8.8 or A2-70)
rail_bearing_allow_MPa = 276     
          # For 6061-T6 aluminum

# Derived Parameters
bolt_area_mm2 = (math.pi / 4) * bolt_diameter_mm**2
load_per_bolt_N = thrust_N / num_bolts

# Optional: include engine weight (simplified vector addition)
vertical_load_per_bolt_N = engine_weight_N / num_bolts
total_shear_per_bolt_N = (load_per_bolt_N**2 + vertical_load_per_bolt_N**2)**0.5

# Shear Stress Check
shear_stress_MPa = total_shear_per_bolt_N / bolt_area_mm2
shear_safety_factor = bolt_shear_allow_MPa / shear_stress_MPa

# Railing Thickness Check (for bearing stress)
required_rail_thickness_mm = total_shear_per_bolt_N / (rail_bearing_allow_MPa * bolt_diameter_mm)

# Output
print("==== Mount Bolt & Rail Analysis ====")
print(f"Thrust Load (N):           {thrust_N}")
print(f"Number of Bolts:           {num_bolts}")
print(f"Load per Bolt (N):         {load_per_bolt_N:.2f}")
print(f"Total Shear per Bolt (N):  {total_shear_per_bolt_N:.2f}")
print(f"Bolt Shear Area (mm^2):    {bolt_area_mm2:.2f}")
print(f"Shear Stress (MPa):        {shear_stress_MPa:.2f}")
print(f"Bolt Shear Safety Factor:  {shear_safety_factor:.1f}")
print()
print(f"Rail Material:             {rail_material}")
print(f"Min Rail Thickness (mm):   {required_rail_thickness_mm:.3f} (to avoid bearing failure)")


