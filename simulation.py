from matplotlib import pyplot as plt
import numpy as np
from car import CarParameters, calculate_net_car_acceleration
from drivetrain import DrivetrainParameters, calculate_engine_rpm, calculate_wheel_torque
from engine import EngineParameters, calculate_engine_power, calculate_engine_torque

u_gas = 1.0 # Throttle input [0, 1]
dt = 0.01 # seconds

time_hist, speed_hist, rpm_hist, power_hist, gear_hist = [], [], [], [], []

t = 0
current_wheel_speed = 0.0
current_gear = 1

engine_params = EngineParameters()
drivetrain_params = DrivetrainParameters()
car_params = CarParameters()

while current_gear < 6:
    wheel_radius = car_params.wheel_radius

    # Simplification, backward pass assumes engine rpm always equal wheel speed
    engine_rpm = calculate_engine_rpm(current_wheel_speed, wheel_radius, current_gear, drivetrain_params)

    if engine_rpm < engine_params.idle_rpm:
        engine_rpm = engine_params.idle_rpm

    # 2nd order approximation of a motor torque curve    
    engine_torque = calculate_engine_torque(engine_rpm, u_gas, engine_params)
    engine_power = calculate_engine_power(engine_rpm, engine_torque)

    # Forward pass, send engine torque to wheels
    wheel_torque = calculate_wheel_torque(engine_torque, engine_rpm, current_gear, drivetrain_params)

    # Simplification, assumes current wheel speed = car speed meaning no slip
    a_net = calculate_net_car_acceleration(current_wheel_speed, wheel_torque, car_params)

    # Automatic upshifting for simulation purpose
    if engine_rpm > engine_params.redline_rpm - 500:
        current_gear += 1

    # Euler sim step
    current_wheel_speed += a_net * dt
    t += dt

    # Record data
    time_hist.append(t)
    speed_hist.append(current_wheel_speed * 3.6) # Convert m/s to km/h
    rpm_hist.append(engine_rpm)
    power_hist.append(engine_power)
    gear_hist.append(current_gear)

time_hist = np.array(time_hist)
speed_hist = np.array(speed_hist)
rpm_hist = np.array(rpm_hist)
power_hist = np.array(power_hist)
gear_hist = np.array(gear_hist)

fig, axs = plt.subplots(3, 1, figsize=(10, 10), sharex=True)

# Plot Speed Profile
axs[0].plot(time_hist, speed_hist, color='tab:blue', linewidth=2.5)
axs[0].set_ylabel('Vehicle Speed (km/h)')
axs[0].set_title('Vehicle Speed over Time')
axs[0].grid(True)

# Plot RPM Profile
axs[1].plot(time_hist, rpm_hist, color='tab:orange', linewidth=2.5)
axs[1].axhline(y=engine_params.redline_rpm, color='r', linestyle='--', alpha=0.6, label='Redline')
axs[1].axhline(y=engine_params.idle_rpm, color='gray', linestyle='--', alpha=0.6, label='Idle')
axs[1].set_ylabel('Engine RPM')
axs[1].set_title('Engine RPM over time')
axs[1].legend()
axs[1].grid(True)

# Plot Motor power
power_hp = power_hist / 1000.0 * 1.35962
axs[2].plot(time_hist, power_hp, color='tab:green', linewidth=2, drawstyle='steps-post')
axs[2].set_ylabel('Motor Power (HP)')
axs[2].set_xlabel('Time (seconds)')
axs[2].set_title('Motor Power over time')
axs[2].grid(True)

plt.tight_layout()
plt.savefig("figs/zero_to_top_gear_simulation.png")
plt.show()