import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
import pandas as pd

# === Aircraft Parameters ===
mass = 13.6  # kg
cd = 0.025   # Upper-bound estimation of drag coefficient
A = 0.6893406  # Reference area (m^2)
rho = 1.225    # Air density at sea level (kg/m^3)
g = 9.81       # Gravity (m/s^2)
#cimbangle = 17.89  # Climb angle in degrees (used in drag estimate)

# === Mission Profile ===
mission_phases = [
    ("Takeoff and Initial Climb", 170, 15.0, 1),
    ("High Speed Climb", 130, 8.33, 1),
    ("Turn", 89.4, 3.6, 8),
    ("High Speed Dash", 111, 13.8, 1),
    ("Turn", 89.4, 3.6, 8),
    ("Pull-Up", 89.4, 1.5, 10),
    ("Turn", 89.4, 3.6, 8),
    ("Descent and Landing", 50, 20, 1),
]

# === Engine Data: PBS TJ-40 Turbojet ===
# Max thrust = 395.89 N, Idle thrust = 25 N (approximation/guess)
# Max fuel flow = 1.26 L/min → convert to kg/s with Jet-A density
jet_a_density = 0.8  # kg/L
fuel_flow_max_kgps = (1.26 / 60) * jet_a_density  # kg/s

# Throttle (0 to 100%)
throttle = np.linspace(0, 100, 11)

# Thrust curve (assume linear from idle to max)
thrust_data = np.linspace(25, 395.89, 11)

# Fuel flow curve (assume linear from 0 to max fuel flow)
fuel_flow_data = np.linspace(0, fuel_flow_max_kgps, 11)

# === Interpolation Functions ===
thrust_interp = interp1d(throttle, thrust_data, kind='linear')
fuel_flow_interp = interp1d(throttle, fuel_flow_data, kind='linear')

# === Drag Helper ===
def calc_drag(v):
    return 0.5 * rho * A * cd * v**2

# === Mission Evaluation ===
total_fuel = 0
time_history = [0]
fuel_remaining = []

print("=== Mission Phase Summary ===")
for phase in mission_phases:
    name, v, duration, n = phase
    drag = calc_drag(v)
    
    required_force = drag
    required_throttle = np.clip(np.interp(required_force, thrust_data, throttle), 0, 100)
    available_thrust = thrust_interp(required_throttle)
    fuel_rate = fuel_flow_interp(required_throttle)
    fuel_used = fuel_rate * duration
    total_fuel += fuel_used
    
    time_history.append(time_history[-1] + duration)
    fuel_remaining.append(total_fuel)
    
    print(f"{name}:")
    print(f"  Velocity = {v:.1f} m/s")
    print(f"  Load Factor = {n}g (ignored in thrust calc)")
    print(f"  Duration = {duration:.2f} s")
    print(f"  Required Thrust ≈ {required_force:.2f} N")
    print(f"  Throttle ≈ {required_throttle:.1f}%")
    print(f"  Fuel Rate = {fuel_rate:.6f} kg/s")
    print(f"  Fuel Used = {fuel_used:.4f} kg\n")

# === Reserve Calculation ===
required_capacity = total_fuel / 0.7  # 30% fuel reserve

print(f"=== Total Fuel Consumption ===")
print(f"Total Fuel Used: {total_fuel:.4f} kg")
print(f"Required Tank Capacity (30% reserve): {required_capacity:.4f} kg")

# === Plot Fuel Usage Over Time ===
plt.figure(figsize=(8, 5))
plt.step(time_history[1:], np.array(fuel_remaining) * 2.204623, where='post', label="Cumulative Fuel Used")
plt.xlabel("Time (s)")
plt.ylabel("Fuel Used (lbm)")
plt.title("Fuel Consumption Over Mission Time (PBS TJ-40)")
plt.grid(True)
plt.legend(edgecolor='black', facecolor='white')
plt.tight_layout()
plt.show()

# === Export Data to CSV and Excel ===
export_data = []
cumulative_fuel = 0
current_time = 0

for phase in mission_phases:
    name, v, duration, n = phase
    drag = calc_drag(v)
    required_force = drag
    required_throttle = np.clip(np.interp(required_force, thrust_data, throttle), 0, 100)
    available_thrust = thrust_interp(required_throttle)
    fuel_rate = fuel_flow_interp(required_throttle)
    fuel_used = fuel_rate * duration
    cumulative_fuel += fuel_used
    
    export_data.append({
        "Mission Phase": name,
        "Start Time (s)": current_time,
        "End Time (s)": current_time + duration,
        "Duration (s)": duration,
        "Velocity (m/s)": v,
        "Load Factor (g)": n,
        "Required Thrust (N)": required_force,
        "Throttle (%)": required_throttle,
        "Fuel Rate (kg/s)": fuel_rate,
        "Fuel Used (kg)": fuel_used,
        "Cumulative Fuel Used (kg)": cumulative_fuel
    })
    
    current_time += duration

# df = pd.DataFrame(export_data)
# df.to_csv("mission_fuel_profile_TJ40.csv", index=False)
# df.to_excel("mission_fuel_profile_TJ40.xlsx", index=False)

print("=== Data export complete ===")
print("CSV: mission_fuel_profile_TJ40.csv")
print("Excel: mission_fuel_profile_TJ40.xlsx")
