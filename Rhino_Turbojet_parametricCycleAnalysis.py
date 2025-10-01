import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import csv

# Rhino Engine Constants
RHINO_THRUST_MAX = 200  # Newtons
RHINO_THRUST_IDLE = 6   # Newtons
RHINO_FUEL_FLOW_MAX_LMIN = 0.55  # L/min at full throttle
JET_A_DENSITY = 800  # g/L
SEC_PER_MIN = 60

# === Core Thermodynamic Functions (unchanged) ===
def diffuser(Ta, Pa, M, eta_d, gamma=1.4, R=287):
    T01 = Ta * (1 + (gamma - 1) / 2 * M**2)
    P01 = Pa * (1 + eta_d * (T01 / Ta - 1)) ** (gamma / (gamma - 1))
    return T01, P01

def compressor(T01, P01, Prc, eta_c, gamma=1.4):
    P02 = P01 * Prc
    T02 = T01 * (1 + (1 / eta_c) * (Prc ** ((gamma - 1) / gamma) - 1))
    return T02, P02

def burner(T02, P02, T04_base, eta_b, Cp1, Cp2, f_lower=0.02):
    f = (Cp2 * T04_base - Cp1 * T02) / (eta_b * 43.15e6)
    f = max(f, f_lower)
    return T04_base, P02, f

def turbine(T04, P04, T01, T02, eta_t, f, Cp2, gamma=1.4):
    T05 = T04 - (T02 - T01) / eta_t
    P05 = P04 * (T05 / T04) ** (gamma / (gamma - 1))
    return T05, P05

def mass_flow_parameter(T, P, gamma=1.4, R=287):
    return (P / np.sqrt(T)) * np.sqrt(gamma / R) * ((gamma + 1) / 2) ** (-(gamma + 1) / (2 * (gamma - 1)))

def nozzle_area(mass_flow_rate, T05, P05, gamma=1.4, R=287):
    MFP = mass_flow_parameter(T05, P05, gamma, R)
    A_star = mass_flow_rate / MFP
    return A_star

# Interpolated Thrust and Fuel Flow
def rhino_thrust_curve(PLA):
    return RHINO_THRUST_IDLE + (RHINO_THRUST_MAX - RHINO_THRUST_IDLE) * PLA

def rhino_fuel_flow_curve(PLA):
    return (RHINO_FUEL_FLOW_MAX_LMIN / SEC_PER_MIN) * JET_A_DENSITY * PLA  # g/s

# Parametric Engine Model
def parametric_cycle_analysis(Ta, Pa, M, Prc, T04_base, PLA,
                               eta_d=1.0, eta_c=1.0, eta_b=1.0, eta_t=1.0,
                               Cp1=1005, Cp2=1150, gamma=1.4):

    T01, P01 = diffuser(Ta, Pa, M, eta_d, gamma)
    T02, P02 = compressor(T01, P01, Prc, eta_c, gamma)
    T04, P04, f = burner(T02, P02, T04_base, eta_b, Cp1, Cp2)
    T05, P05 = turbine(T04, P04, T01, T02, eta_t, f, Cp2, gamma)

    thrust = rhino_thrust_curve(PLA)
    fuel_flow_gps = rhino_fuel_flow_curve(PLA)  # grams/sec
    tsfc = fuel_flow_gps / 1000 / thrust if thrust > 0 else 0  # kg/Ns

    # Estimate specific thrust
    mass_flow_rate = 0.25  # guess, refine later with iteration
    specific_thrust = thrust / mass_flow_rate
    A_star = nozzle_area(mass_flow_rate, T05, P05, gamma)

    return T05, P05, tsfc, specific_thrust, thrust, A_star, fuel_flow_gps

# === CSV Output ===
def generate_performance_data(filename):
    Ta_base = 288.15
    Pa_base = 101325
    T04_base = 1400
    Prc = 2.9

    mach_numbers = np.linspace(0, 2, 5)
    altitudes = np.linspace(0, 15000, 4)
    PLA_values = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]

    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([
            "Mach", "Altitude(m)", "PLA",
            "TSFC(kg/Ns)", "Specific Thrust (m/s)", "Thrust (N)",
            "EGT(K)", "Fuel Flow Rate (g/s)", "Nozzle A* (m^2)"
        ])

        for M in mach_numbers:
            for alt in altitudes:
                for PLA in PLA_values:
                    Ta = Ta_base - 0.0065 * alt
                    Pa = Pa_base * (1 - 0.0065 * alt / Ta_base) ** 5.256

                    T05, _, tsfc, spec_thrust, act_thrust, A_star, fuel_flow = parametric_cycle_analysis(
                        Ta, Pa, M, Prc, T04_base, PLA
                    )

                    writer.writerow([
                        f"{M:.2f}", f"{alt:.0f}", f"{PLA:.2f}",
                        f"{tsfc:.6f}", f"{spec_thrust:.2f}", f"{act_thrust:.2f}",
                        f"{T05:.2f}", f"{fuel_flow:.2f}", f"{A_star:.6e}"
                    ])

# Plotting
def generate_graphs(filename):
    df = pd.read_csv(filename)
    fig, axs = plt.subplots(2, 1)
    axs[0].scatter(df['PLA'], df['TSFC(kg/Ns)'])
    axs[0].set_title("Throttle vs. TSFC (kg/Ns)")
    axs[1].scatter(df['PLA'], df['Thrust (N)'])
    axs[1].set_title("Throttle vs. Thrust (N)")
    plt.tight_layout()
    plt.show()

# === Run ===
generate_performance_data("rhino_engine_output.csv")
generate_graphs("rhino_engine_output.csv")
