import json


def calculate_turbine_efficiency(
    turbine_id: str,
    expected_energy: float,
    actual_energy: float,
) -> str:
    """Calculates turbine efficiency percentage."""

    # Step 1: Stop a math error if expected_energy is 0
    if expected_energy == 0:
        return json.dumps({"error": "Expected energy cannot be 0."})

    # Step 2: Divide actual energy by expected energy, then multiply by 100
    efficiency_percentage = (actual_energy / expected_energy) * 100

    # Step 3: Put the values into the exact format from the document
    result = {
        "turbine_id": turbine_id,
        "expected_energy": expected_energy,
        "actual_energy": actual_energy,
        "efficiency_percentage": round(efficiency_percentage, 2),
    }

    # Step 4: Return the result as clean JSON text
    return json.dumps(result, indent=4)
