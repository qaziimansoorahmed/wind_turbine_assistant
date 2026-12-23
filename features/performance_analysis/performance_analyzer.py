import json


def analyze_turbine_performance(
    turbine_id: str,
    efficiency_percentage: float,
) -> str:
    """Checks efficiency against company rules and gives a recommendation."""

    # Step 1: Check which company rule matches the efficiency percentage
    if efficiency_percentage >= 90:
        status = "Excellent"
        recommendation = "No immediate action required."
    elif efficiency_percentage >= 75:
        status = "Normal"
        recommendation = "Continue monitoring."
    else:
        status = "Poor"
        recommendation = "Maintenance inspection required."

    # Step 2: Put the values into the exact format from the document
    result = {
        "turbine_id": turbine_id,
        "efficiency_percentage": efficiency_percentage,
        "performance_status": status,
        "recommendation": recommendation,
    }

    # Step 3: Return the result as clean JSON text
    return json.dumps(result, indent=4)
