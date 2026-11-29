import math


class Body:
    def __init__(self, mass, temperature, specific_heat):
        if mass <= 0 or specific_heat <= 0:
            raise ValueError("Mass and specific heat must be positive.")
        if temperature < 0:
            raise ValueError("Initial temperature must be 0 °C or higher.")

        self.mass = mass
        self.temperature = temperature
        self.specific_heat = specific_heat
        self.heatcapacity = mass * specific_heat
        self.T0 = temperature
        self.temperature_change = []

    def add_heat(self, heat):
        self.temperature += heat / self.heatcapacity
        return self.temperature

    def true_temperature_step(self, dt, conductivity, other_Body):
        t = (len(self.temperature_change) + 1) * dt

        dT0 = self.T0 - other_Body.T0
        alfa = 1 / self.heatcapacity + 1 / other_Body.heatcapacity

        dQ = (dT0 / alfa) * (1 - math.exp(-alfa * t * conductivity))

        self.temperature = self.T0 - dQ / self.heatcapacity
        other_Body.temperature = other_Body.T0 + dQ / other_Body.heatcapacity

        self.temperature_change.append(self.temperature)
        other_Body.temperature_change.append(other_Body.temperature)
        

    def temperature_step(
        self, dt, conductivity, other_Body,
        environment_temperature=0, environment_conductivity=0
    ):
        dT = self.temperature - other_Body.temperature
        dTenv1 = self.temperature - environment_temperature
        dTenv2 = other_Body.temperature - environment_temperature

        dQ1 = (conductivity * dT + environment_conductivity * dTenv1) * dt
        dQ2 = (-conductivity * dT + environment_conductivity * dTenv2) * dt

        self.add_heat(-dQ1)
        other_Body.add_heat(-dQ2)

        self.temperature_change.append(self.temperature)
        other_Body.temperature_change.append(other_Body.temperature)


if __name__ == "__main__":
    body = Body(mass=100, temperature=200, specific_heat=0.15)
    print(f"+20 J: {body.add_heat(20):.6f} °C")
    print(f"-40 J: {body.add_heat(-40):.6f} °C")

    dt = 0.01

    hot = Body(mass=2, temperature=80, specific_heat=5)
    cold = Body(mass=2, temperature=20, specific_heat=5)

    hot.temperature_step(dt, conductivity=1, other_Body=cold)
    print(f"Bodies: {hot.temperature:.6f}, {cold.temperature:.6f} °C")

    hot = Body(mass=2, temperature=80, specific_heat=5)
    cold = Body(mass=2, temperature=20, specific_heat=5)

    hot.temperature_step(
        dt, conductivity=0, other_Body=cold,
        environment_temperature=50, environment_conductivity=1
    )
    print(f"Environment: {hot.temperature:.6f}, {cold.temperature:.6f} °C")

    hot = Body(mass=2, temperature=80, specific_heat=5)
    cold = Body(mass=2, temperature=20, specific_heat=5)

    hot.temperature_step(
        dt, conductivity=1, other_Body=cold,
        environment_temperature=50, environment_conductivity=1
    )
    print(f"Bodies and environment: {hot.temperature:.6f}, {cold.temperature:.6f} °C")

    hot = Body(mass=2, temperature=80, specific_heat=5)
    cold = Body(mass=2, temperature=20, specific_heat=5)

    exact_hot = Body(mass=2, temperature=80, specific_heat=5)
    exact_cold = Body(mass=2, temperature=20, specific_heat=5)

    print("\nTime (s) | Hot (num) | Hot (exact) | Cold (num) | Cold (exact)")
    print(
        f"{0.0:8.2f} | "
        f"{hot.temperature:9.6f} | {exact_hot.temperature:11.6f} | "
        f"{cold.temperature:10.6f} | {exact_cold.temperature:12.6f}"
    )

    for step in range(1, 101):
        hot.temperature_step(dt, conductivity=1, other_Body=cold)
        exact_hot.true_temperature_step(dt, conductivity=1, other_Body=exact_cold)

        print(
            f"{step * dt:8.2f} | "
            f"{hot.temperature:9.6f} | {exact_hot.temperature:11.6f} | "
            f"{cold.temperature:10.6f} | {exact_cold.temperature:12.6f}"
        )