import json


def calculate_expected_energy(
    turbine_id: str,
    rated_power: float,
    operating_hours: float,
) -> str:
    """Calculates expected electricity generation in kWh."""

    # Step 1: Multiply rated power (kW) by operating hours
    expected_energy = rated_power * operating_hours

    # Step 2: Put the values into the exact format from the document
    result = {
        "turbine_id": turbine_id,
        "rated_power": rated_power,
        "operating_hours": operating_hours,
        "expected_energy": expected_energy,
    }

    # Step 3: Return the result as clean JSON text
    return json.dumps(result, indent=4)
