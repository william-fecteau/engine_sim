from dataclasses import dataclass
import numpy as np
import matplotlib.pyplot as plt

@dataclass
class EngineParameters:
    T_max: float = 200.0  # Peak torque (Nm)
    omega_peak: float = 3500.0 # RPM where peak torque occurs
    b: float = 0.000015 # Curvature coefficient, how quickly torque drops off
    idle_rpm: float = 800.0
    redline_rpm: float = 6000.0

def calculate_engine_torque(rpm, u_gas, engine_params: EngineParameters):
    T_max = engine_params.T_max
    omega_peak = engine_params.omega_peak
    b = engine_params.b

    torque_potential = T_max - b * (rpm - omega_peak) ** 2
    torque_output = u_gas * torque_potential
    
    return np.maximum(torque_output, 0.0)

def calculate_engine_power(rpm, torque):
    omega_rad_s = rpm * (2 * np.pi / 60)
    return torque * omega_rad_s

if  __name__ == "__main__":
    rpm = np.linspace(800, 6000, 500)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10), sharex=True)

    gas_values = [0.25, 0.5, 0.75, 1.0]
    engine_params = EngineParameters()

    for gas in gas_values:
        torque = calculate_engine_torque(rpm, gas, engine_params)
        ax1.plot(rpm, torque, label=f'Torque @ {int(gas*100)}% Throttle')

    ax1.set_title('Simulated Torque Curve vs RPM')
    ax1.set_ylabel('Torque (Nm)')
    ax1.grid(True)
    ax1.legend()

    for gas in gas_values:
        torque = calculate_engine_torque(rpm, gas, engine_params)
        power_kw = calculate_engine_power(rpm, torque) / 1000.0
        ax2.plot(rpm, power_kw, label=f'Power @ {int(gas*100)}% Throttle', linestyle='--')

    ax2.set_title('Simulated Power Curve vs RPM')
    ax2.set_xlabel('Engine RPM')
    ax2.set_ylabel('Power (kW)')
    ax2.grid(True)
    ax2.legend()

    plt.tight_layout()
    plt.savefig('figs/torque_power_curves.png')
    plt.show()
    plt.close()