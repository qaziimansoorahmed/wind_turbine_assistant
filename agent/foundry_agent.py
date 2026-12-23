import os
import json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, FunctionTool

# Import the three wind turbine functions you already tested
from features.expected_energy.energy_calculator import calculate_expected_energy
from features.turbine_efficiency.efficiency_calculator import (
    calculate_turbine_efficiency,
)
from features.performance_analysis.performance_analyzer import (
    analyze_turbine_performance,
)

# Step 1: Load secret settings from the .env file
load_dotenv()
PROJECT_ENDPOINT = os.getenv("PROJECT_ENDPOINT")
MODEL_DEPLOYMENT_NAME = os.getenv("MODEL_DEPLOYMENT_NAME")

# Check early if .env values are missing so you get a clear message
if not PROJECT_ENDPOINT or not MODEL_DEPLOYMENT_NAME:
    raise ValueError(
        "Missing values in .env file. Please check PROJECT_ENDPOINT and MODEL_DEPLOYMENT_NAME."
    )

# Step 2: Tell the AI its role and company rules
AGENT_INSTRUCTIONS = """
You are an Intelligent Wind Turbine Performance Monitoring Assistant.
Always use the provided tools for calculations and performance analysis—never guess.

Company performance thresholds:
- 90% or above: Excellent (No immediate action required.)
- 75% to 89.99%: Normal (Continue monitoring.)
- Below 75%: Poor (Maintenance inspection required.)

Present results clearly using the turbine ID, energy in kWh, efficiency percentage, status, and recommendation.
"""

# Step 3: Describe Function 1 — Expected Energy
expected_energy_tool = FunctionTool(
    name="calculate_expected_energy",
    description="Calculate expected electricity generation (kWh) from rated power and operating hours.",
    strict=False,
    parameters={
        "type": "object",
        "properties": {
            "turbine_id": {"type": "string", "description": "Turbine ID, e.g. WT-101."},
            "rated_power": {"type": "number", "description": "Rated power capacity in kW."},
            "operating_hours": {"type": "number", "description": "Total operating hours."},
        },
        "required": ["turbine_id", "rated_power", "operating_hours"],
    },
)

# Step 4: Describe Function 2 — Turbine Efficiency
efficiency_tool = FunctionTool(
    name="calculate_turbine_efficiency",
    description="Calculate turbine efficiency percentage from expected energy and actual energy.",
    strict=False,
    parameters={
        "type": "object",
        "properties": {
            "turbine_id": {"type": "string", "description": "Turbine ID, e.g. WT-101."},
            "expected_energy": {"type": "number", "description": "Expected energy in kWh."},
            "actual_energy": {"type": "number", "description": "Actual energy generated in kWh."},
        },
        "required": ["turbine_id", "expected_energy", "actual_energy"],
    },
)

# Step 5: Describe Function 3 — Performance Analysis
analysis_tool = FunctionTool(
    name="analyze_turbine_performance",
    description="Evaluate turbine performance status and maintenance recommendation from efficiency percentage.",
    strict=False,
    parameters={
        "type": "object",
        "properties": {
            "turbine_id": {"type": "string", "description": "Turbine ID, e.g. WT-101."},
            "efficiency_percentage": {
                "type": "number",
                "description": "Efficiency percentage value, e.g. 65.0.",
            },
        },
        "required": ["turbine_id", "efficiency_percentage"],
    },
)


def run_selected_function(function_name: str, arguments: dict) -> str:
    """Runs the matching Python function requested by the AI."""

    if function_name == "calculate_expected_energy":
        return calculate_expected_energy(**arguments)

    if function_name == "calculate_turbine_efficiency":
        return calculate_turbine_efficiency(**arguments)

    if function_name == "analyze_turbine_performance":
        return analyze_turbine_performance(**arguments)

    return f"Unknown function: {function_name}"


def ask_assistant(user_question: str) -> str:
    """Sends a question to Azure AI Foundry and returns the final answer."""

    # Step 6: Connect to Azure AI Foundry using your 'az login' account
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=PROJECT_ENDPOINT, credential=credential) as project_client,
        project_client.get_openai_client() as openai_client,
    ):
        # Step 7: Create/update the agent with all 3 tools (separate name from your first project)
        agent = project_client.agents.create_version(
            agent_name="WindTurbinePerformanceAssistant",
            definition=PromptAgentDefinition(
                model=MODEL_DEPLOYMENT_NAME,
                instructions=AGENT_INSTRUCTIONS,
                tools=[expected_energy_tool, efficiency_tool, analysis_tool],
            ),
        )

        # Step 8: Send the user's question to the agent
        response = openai_client.responses.create(
            input=user_question,
            extra_body={
                "agent_reference": {"name": agent.name, "type": "agent_reference"}
            },
        )

        # Step 9: Run any tool(s) the AI asks for and send the results back
        while True:
            tool_results = []

            for item in response.output:
                if item.type == "function_call":
                    print(f"[Running tool: {item.name}...]")
                    args = json.loads(item.arguments)
                    result = run_selected_function(item.name, args)
                    tool_results.append(
                        {
                            "type": "function_call_output",
                            "call_id": item.call_id,
                            "output": result,
                        }
                    )

            # Stop once the AI has no more tools to call
            if not tool_results:
                break

            # Send tool results back so the AI can write the final report
            response = openai_client.responses.create(
                input=tool_results,
                previous_response_id=response.id,
                extra_body={
                    "agent_reference": {"name": agent.name, "type": "agent_reference"}
                },
            )

        # Step 10: Return the final answer text
        return response.output_text
