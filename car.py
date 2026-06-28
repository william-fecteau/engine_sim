from dataclasses import dataclass


@dataclass
class CarParameters:
    wheel_radius: float = 0.32 # meters
    mass: float = 1200.0 # kg
    coeff_rolling_resistance: float = 0.015
    frontal_surface_area: float = 2.2 # m^2
    drag_coefficient: float = 0.32
    g = 9.81 # m/s^2
    air_density = 1.2 # kg/m^3


def calculate_net_car_acceleration(vehicle_speed, wheel_torque, car_params: CarParameters):
    mass = car_params.mass
    g = car_params.g

    F_drive = wheel_torque / car_params.wheel_radius
    F_drag = 0.5 * car_params.air_density * car_params.drag_coefficient * car_params.frontal_surface_area * (vehicle_speed ** 2)
    F_rolling_resistance = mass * g * car_params.coeff_rolling_resistance
    F_net = F_drive #- F_drag - F_rolling_resistance

    a_net = F_net / mass

    return a_net