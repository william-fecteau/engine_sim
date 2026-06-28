from dataclasses import dataclass, field
import numpy as np
import matplotlib.pyplot as plt

@dataclass
class DrivetrainParameters:
    gear_ratios: dict = field(default_factory=lambda: {
        0: 0.0,    # Neutral
        1: 3.5,    # 1st gear
        2: 2.1,    # 2nd gear
        3: 1.5,    # 3rd gear
        4: 1.0,    # 4th gear
        5: 0.8     # 5th gear
    })
    differential_ratio: float = 4.1
    mechanical_efficiency: float = 0.9

def calculate_wheel_torque(engine_torque, engine_rpm, gear, drivetrain_params: DrivetrainParameters):
    gear_ratios = drivetrain_params.gear_ratios
    final_drive = drivetrain_params.differential_ratio
    efficiency = drivetrain_params.mechanical_efficiency

    total_ratio = gear_ratios[gear] * final_drive

    wheel_torque = engine_torque * total_ratio * efficiency

    return wheel_torque


def calculate_engine_rpm(wheel_speed, wheel_radius, gear, drivetrain_params: DrivetrainParameters):
    """
    We assume the drivetrain is infinitely rigid, meaning wheel speed is exactly matching the engine speed.
    This way, the engine torque is the only source of torque.
    """
    gear_ratios = drivetrain_params.gear_ratios
    final_drive = drivetrain_params.differential_ratio

    total_ratio = gear_ratios[gear] * final_drive
    
    wheel_omega = wheel_speed / wheel_radius # rad/s
    engine_rpm = wheel_omega * (60.0 / (2.0 * np.pi)) * total_ratio

    if engine_rpm < 800:
        engine_rpm = 0
    
    if engine_rpm > 6000:
        engine_rpm = 6000

    return engine_rpm


if __name__ == "__main__":
    plt.figure(figsize=(10, 6))

    drivetrain_params = DrivetrainParameters()
    wheel_radius = 0.32

    speeds_kmh = np.linspace(0, 250, 500)
    speeds_mps = speeds_kmh / 3.6

    for gear, ratio in drivetrain_params.gear_ratios.items():
        rpms = calculate_engine_rpm(speeds_mps, wheel_radius, gear, drivetrain_params)
        
        valid = rpms < 6499
        plt.plot(speeds_kmh[valid], rpms[valid], label=f'Gear {gear} (ratio: {ratio})', linewidth=2)

    plt.axhline(y=6000, color='r', linestyle='--', alpha=0.5, label='Redline (6000 RPM)')
    plt.axhline(y=800, color='gray', linestyle=':', alpha=0.7, label='Idle (800 RPM)')
    plt.title('Vehicle Speed vs. Engine RPM per Gear')
    plt.xlabel('Vehicle Speed (km/h)')
    plt.ylabel('Engine RPM')
    plt.ylim(0, 7000)
    plt.grid(True)
    plt.legend()
    plt.savefig('figs/speed_vs_rpm_actual.png')
    plt.show()
    plt.close()