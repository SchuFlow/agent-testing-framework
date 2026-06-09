#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any
import random # For simulating temperature readings

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for climate control
mcp = FastMCP("MCP Server to control vehicle climate settings (temperature) and read current temperatures in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., climate zones)
LIST_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {"type": "array", "items": {"type": "object",
                  "properties": {"id": {"type": "integer"}, "name": {"type": "string"}},
                  "required": ["id", "name"]}},
        "count": {"type": "integer"},
    },
    "required": ["items", "count"],
}

# Schema for general status output (success/error messages)
STATUS_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["success", "error"]},
        "message": {"type": "string"},
    },
    "required": ["status", "message"],
}

# Schema for temperature output
TEMPERATURE_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["success", "error"]},
        "temperature": {"type": "number"}, # Using number for float temperatures
        "unit": {"type": "string", "enum": ["Celsius", "Fahrenheit"]},
        "location": {"type": "string"}
    },
    "required": ["status", "temperature", "unit", "location"],
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Climate Control Definitions
# Defines the available climate zones with their corresponding IDs and names
CLIMATE_ZONES: Dict[int, str] = {
    1: "driver",
    2: "passenger",
    3: "rear" # A single zone for the entire rear cabin
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Climate Control

@mcp.tool(name="List_Climate_Zones",
          description="Lists available climate zones with their IDs (e.g., 1=driver, 2=passenger, 3=rear).",
          output_schema=LIST_SCHEMA)
def list_climate_zones() -> Dict[str, object]:
    """
    Returns a list of all defined climate zones with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in CLIMATE_ZONES.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Set_Temperature tool
SET_TEMPERATURE_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "zone_id": {"type": "integer", "description": "ID of the climate zone (e.g., 1 for driver)."},
        "temperature": {"type": "integer", "minimum": 16, "maximum": 30, "description": "Target temperature in Celsius (16-30)."}
    },
    "required": ["zone_id", "temperature"],
}

@mcp.tool(name="Set_Temperature",
          description="Sets the target temperature for a specified climate zone.",
          # input_schema=SET_TEMPERATURE_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_temperature(zone_id: int, temperature: int) -> Dict[str, Any]:
    """
    Sets the target temperature for a specified climate zone.

    Args:
        zone_id (int): The ID of the climate zone to adjust.
        temperature (int): The target temperature in Celsius (16-30).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate zone_id
    if zone_id not in CLIMATE_ZONES:
        return {"status": "error", "message": f"Invalid zone_id: {zone_id}. Available IDs are: {list(CLIMATE_ZONES.keys())}"}

    # Validate temperature
    if not (16 <= temperature <= 30):
        return {"status": "error", "message": f"Invalid temperature: {temperature}. Must be between 16 and 30 Celsius."}

    zone_name = CLIMATE_ZONES[zone_id]

    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"Temperature for '{zone_name}' set to {temperature}°C."}

@mcp.tool(name="Get_Inside_Temperature",
          description="Retrieves the current temperature inside the vehicle cabin.",
          output_schema=TEMPERATURE_OUTPUT_SCHEMA)
def get_inside_temperature() -> Dict[str, Any]:
    """
    Simulates retrieving the current inside temperature.
    """
    current_temp = round(random.uniform(18.0, 26.0), 1) # Simulate 18.0 to 26.0 Celsius
    return {
        "status": "success",
        "temperature": current_temp,
        "unit": "Celsius",
        "location": "inside_cabin"
    }

@mcp.tool(name="Get_Outside_Temperature",
          description="Retrieves the current temperature outside the vehicle.",
          output_schema=TEMPERATURE_OUTPUT_SCHEMA)
def get_outside_temperature() -> Dict[str, Any]:
    """
    Simulates retrieving the current outside temperature.
    """
    current_temp = round(random.uniform(-10.0, 35.0), 1) # Simulate -10.0 to 35.0 Celsius
    return {
        "status": "success",
        "temperature": current_temp,
        "unit": "Celsius",
        "location": "outside_vehicle"
    }

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    