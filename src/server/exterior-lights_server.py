#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for exterior light control
mcp = FastMCP("MCP Server to control vehicle exterior lights in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., light zones, light states)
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

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Exterior Light Control Definitions
# Defines the available exterior light zones with their corresponding IDs and names
EXTERIOR_LIGHT_ZONES: Dict[int, str] = {
    1: "headlights_low_beam",
    2: "headlights_high_beam",
    3: "taillights",
    4: "fog_lights_front",
    5: "fog_lights_rear",
    6: "daytime_running_lights",
    7: "turn_signal_left",
    8: "turn_signal_right",
    9: "hazard_lights", # Typically flashes both turn signals
    10: "all_exterior_lights" # For a general on/off command
}

# Defines the possible states for lights (on/off, auto, etc.)
EXTERIOR_LIGHT_STATES: Dict[int, str] = {
    0: "off",
    1: "on",
    2: "auto", # For lights that have an automatic mode (e.g., headlights)
    3: "flash" # For turn signals, hazard lights, or high beam flash
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Exterior Light Control

@mcp.tool(name="List_Exterior_Light_Zones",
          description="Lists available exterior light zones with their IDs.",
          output_schema=LIST_SCHEMA)
def list_exterior_light_zones() -> Dict[str, object]:
    """
    Returns a list of all defined exterior light zones with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in EXTERIOR_LIGHT_ZONES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Exterior_Light_States",
          description="Lists available exterior light states with their IDs (0=off, 1=on, 2=auto, 3=flash).",
          output_schema=LIST_SCHEMA)
def list_exterior_light_states() -> Dict[str, object]:
    """
    Returns a list of all defined exterior light states with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in EXTERIOR_LIGHT_STATES.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Set_Exterior_Light_State tool
SET_EXTERIOR_LIGHT_STATE_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "light_id": {"type": "integer", "description": "ID of the exterior light zone (e.g., 1 for low beams, 9 for hazard lights)."},
        "state_id": {"type": "integer", "enum": [0, 1, 2, 3], "description": "State ID (0=off, 1=on, 2=auto, 3=flash)."}
    },
    "required": ["light_id", "state_id"],
}

@mcp.tool(name="Set_Exterior_Light_State",
          description="Sets the state (on, off, auto, flash) for a specified exterior light zone.",
          # input_schema=SET_EXTERIOR_LIGHT_STATE_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_exterior_light_state(light_id: int, state_id: int) -> Dict[str, Any]:
    """
    Sets the state for a specified exterior light zone.

    Args:
        light_id (int): The ID of the exterior light zone to control.
        state_id (int): The state to set (0=off, 1=on, 2=auto, 3=flash).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate light_id
    if light_id not in EXTERIOR_LIGHT_ZONES:
        return {"status": "error", "message": f"Invalid light_id: {light_id}. Available IDs are: {list(EXTERIOR_LIGHT_ZONES.keys())}"}

    # Validate state_id
    if state_id not in EXTERIOR_LIGHT_STATES:
        return {"status": "error", "message": f"Invalid state_id: {state_id}. Must be 0 (off), 1 (on), 2 (auto), or 3 (flash)."}

    light_name = EXTERIOR_LIGHT_ZONES[light_id]
    state_name = EXTERIOR_LIGHT_STATES[state_id]

    # Add some basic logic for valid state transitions/combinations
    if state_id == 3 and light_id not in [7, 8, 9]: # Only turn signals and hazards can flash
        return {"status": "error", "message": f"Light '{light_name}' cannot be set to '{state_name}' state."}
    if state_id == 2 and light_id not in [1, 6]: # Only headlights/DRL typically have 'auto'
        return {"status": "error", "message": f"Light '{light_name}' cannot be set to '{state_name}' state."}
    if light_id == 9 and state_id == 1: # Hazard lights are typically a toggle, not just 'on'
        state_name = "activated" # Adjust message for hazards
        return {"status": "success", "message": f"Hazard lights {state_name}."}
    elif light_id == 9 and state_id == 0:
        state_name = "deactivated"
        return {"status": "success", "message": f"Hazard lights {state_name}."}


    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"Exterior light '{light_name}' set to '{state_name}'."}

# Input schema for the Set_Exterior_Light_Brightness tool
SET_EXTERIOR_LIGHT_BRIGHTNESS_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "light_id": {"type": "integer", "description": "ID of the exterior light zone (e.g., 1 for low beams)."},
        "brightness": {"type": "integer", "minimum": 0, "maximum": 100, "description": "Brightness level (0-100%)."}
    },
    "required": ["light_id", "brightness"],
}

@mcp.tool(name="Set_Exterior_Light_Brightness",
          description="Sets the brightness level for a specified exterior light zone (if supported).",
          # input_schema=SET_EXTERIOR_LIGHT_BRIGHTNESS_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_exterior_light_brightness(light_id: int, brightness: int) -> Dict[str, Any]:
    """
    Sets the brightness level for a specified exterior light zone.

    Args:
        light_id (int): The ID of the exterior light zone to control.
        brightness (int): The brightness level (0-100%).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate light_id
    if light_id not in EXTERIOR_LIGHT_ZONES:
        return {"status": "error", "message": f"Invalid light_id: {light_id}. Available IDs are: {list(EXTERIOR_LIGHT_ZONES.keys())}"}

    # Not all lights support brightness control (e.g., turn signals are usually just on/off)
    # This is a simplified check; a real system would have more granular capabilities per light.
    if light_id in [7, 8, 9]: # Turn signals, hazard lights typically don't have brightness control
        return {"status": "error", "message": f"Brightness control is not applicable for '{EXTERIOR_LIGHT_ZONES[light_id]}'."}

    # Validate brightness
    if not (0 <= brightness <= 100):
        return {"status": "error", "message": f"Invalid brightness: {brightness}. Must be between 0 and 100."}

    light_name = EXTERIOR_LIGHT_ZONES[light_id]

    return {"status": "success", "message": f"Exterior light '{light_name}' brightness set to {brightness}%."}


# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    