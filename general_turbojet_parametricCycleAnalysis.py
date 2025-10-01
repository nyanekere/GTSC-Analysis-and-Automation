import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import csv

# === Core Thermodynamic Functions ===
def diffuser(Ta, Pa, M, eta_d, gamma=1.4, R=287):
    T01 = Ta * (1 + (gamma - 1) / 2 * M**2)
    P01 = Pa * (1 + eta_d * (T01 / Ta - 1)) ** (gamma / (gamma - 1))
    return T01, P01

def compressor(T01, P01, Prc, eta_c, gamma=1.4):
    P02 = P01 * Prc
    T02 = T01 * (1 + (1 / eta_c) * (Prc ** ((gamma - 1) / gamma) - 1))
    return T02, P02

# Thrust Scaling Based on PLA
def thrust_scaling_factor(PLA):
    value = (388.09 * PLA + 23.77) / (388.09 + 23.77)
    return value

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

# Parametric Engine Model
def parametric_cycle_analysis(Ta, Pa, M, Prc, T04_base, PLA, mass_flow_rate,
                               eta_d=1.0, eta_c=1.0, eta_b=1.0, eta_t=1.0,
                               Cp1=1005, Cp2=1150, gamma=1.4):

    T01, P01 = diffuser(Ta, Pa, M, eta_d, gamma)
    T02, P02 = compressor(T01, P01, Prc, eta_c, gamma)
    T04, P04, f = burner(T02, P02, T04_base, eta_b, Cp1, Cp2)
    T05, P05 = turbine(T04, P04, T01, T02, eta_t, f, Cp2, gamma)
    A_star = nozzle_area(mass_flow_rate, T05, P05, gamma)

    R = 287
    a = np.sqrt(gamma * R * Ta)
    u = M * a if M > 0 else 1  # Avoid division by zero

    specific_thrust = u
    scaled_specific_thrust = specific_thrust * thrust_scaling_factor(PLA)
    thrust = scaled_specific_thrust * mass_flow_rate  # Thrust in N
    tsfc = f / scaled_specific_thrust  # TSFC in kg/(N·s)

    return T05, P05, tsfc, scaled_specific_thrust, thrust, A_star

# CSV Generation Function
def generate_performance_data(filename):
    Ta_base = 288.15          # Sea level ambient temp (K)
    Pa_base = 101325          # Sea level ambient pressure (Pa)
    T04_base = 1400           # Turbine inlet temp (K)
    Prc = 2.9                 # Compressor pressure ratio
    mass_flow_rate = 0.29     # Mass flow rate (kg/s)

    mach_numbers = np.linspace(0, 2, 5)
    altitudes = np.linspace(0, 15000, 4)
    #PLA_values = np.linspace(0, 1.0, 10)
    PLA_values = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]

    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([
            "Mach", "Altitude(m)", "PLA",
            "TSFC(kg/Ns)", "Specific Thrust (m/s)", "Thrust (N)",
            "EGT(K)", "Fuel Flow Rate", "Total Mass Flow", "Bypass Ratio"
        ])

        for M in mach_numbers:
            for alt in altitudes:
                for PLA in PLA_values:
                    Ta = Ta_base - 0.0065 * alt
                    Pa = Pa_base * (1 - 0.0065 * alt / Ta_base) ** 5.256

                    T05, _, tsfc, spec_thrust, act_thrust, _ = parametric_cycle_analysis(
                        Ta, Pa, M, Prc, T04_base, PLA, mass_flow_rate
                    )

                    writer.writerow([
                        f"{M:.2f}", f"{alt:.0f}", f"{PLA:.2f}",
                        f"{tsfc:.6f}", f"{spec_thrust:.2f}", f"{act_thrust:.2f}",
                        f"{T05:.2f}", "", "", ""
                    ])

# Graphs of Thrust and TSFC vs Throttle using CSV
def generate_graphs(filename):
    df = pd.read_csv(filename)
    print(df.head())

    fig, axs = plt.subplots(2, 1)
    axs[0].scatter(df['PLA'], df['TSFC(kg/Ns)'])
    axs[0].set_title("Throttle vs. TSFC (kg/Ns)")

    axs[1].scatter(df['PLA'], df['Thrust (N)'])
    axs[1].set_title("Throttle vs. Thrust (N)")

    plt.tight_layout()
    plt.show()

# Run the functions
generate_performance_data("engine_performance_output.csv")
generate_graphs("engine_performance_output.csv")
