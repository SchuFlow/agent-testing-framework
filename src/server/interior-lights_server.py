#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for interior light control
mcp = FastMCP("MCP Server to control vehicle interior lights (dome, ambient, reading, etc.) in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., light zones, light states, colors)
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
# Interior Light Control Definitions
# Defines the available interior light zones with their corresponding IDs and names
INTERIOR_LIGHT_ZONES: Dict[int, str] = {
    1: "dome_lights",
    2: "reading_lights_front",
    3: "reading_lights_rear",
    4: "ambient_lighting_dashboard",
    5: "ambient_lighting_doors",
    6: "ambient_lighting_footwell",
    7: "glove_box_light",
    8: "trunk_light",
    9: "all_interior_lights" # For a general on/off command
}

# Defines the possible states for interior lights
INTERIOR_LIGHT_STATES: Dict[int, str] = {
    0: "off",
    1: "on",
    2: "auto", # For lights that react to door opening, ignition, etc.
    3: "dim" # For lights that can be dimmed
}

# Defines available colors for ambient lighting
AMBIENT_COLORS: Dict[int, str] = {
    1: "red", 2: "green", 3: "blue", 4: "white", 5: "purple", 6: "orange", 7: "cyan", 8: "yellow", 9: "custom"
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Interior Light Control

@mcp.tool(name="List_Interior_Light_Zones",
          description="Lists available interior light zones with their IDs.",
          output_schema=LIST_SCHEMA)
def list_interior_light_zones() -> Dict[str, object]:
    """
    Returns a list of all defined interior light zones with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in INTERIOR_LIGHT_ZONES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Interior_Light_States",
          description="Lists available interior light states with their IDs (0=off, 1=on, 2=auto, 3=dim).",
          output_schema=LIST_SCHEMA)
def list_interior_light_states() -> Dict[str, object]:
    """
    Returns a list of all defined interior light states with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in INTERIOR_LIGHT_STATES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Ambient_Colors",
          description="Lists available ambient light colors with their IDs.",
          output_schema=LIST_SCHEMA)
def list_ambient_colors() -> Dict[str, object]:
    """
    Returns a list of all defined ambient light colors with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in AMBIENT_COLORS.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Set_Interior_Light_State tool
SET_INTERIOR_LIGHT_STATE_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "light_id": {"type": "integer", "description": "ID of the interior light zone (e.g., 1 for dome lights, 9 for all)."},
        "state_id": {"type": "integer", "enum": [0, 1, 2, 3], "description": "State ID (0=off, 1=on, 2=auto, 3=dim)."}
    },
    "required": ["light_id", "state_id"],
}

@mcp.tool(name="Set_Interior_Light_State",
          description="Sets the state (on, off, auto, dim) for a specified interior light zone.",
          # input_schema=SET_INTERIOR_LIGHT_STATE_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_interior_light_state(light_id: int, state_id: int) -> Dict[str, Any]:
    """
    Sets the state for a specified interior light zone.

    Args:
        light_id (int): The ID of the interior light zone to control.
        state_id (int): The state to set (0=off, 1=on, 2=auto, 3=dim).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate light_id
    if light_id not in INTERIOR_LIGHT_ZONES:
        return {"status": "error", "message": f"Invalid light_id: {light_id}. Available IDs are: {list(INTERIOR_LIGHT_ZONES.keys())}"}

    # Validate state_id
    if state_id not in INTERIOR_LIGHT_STATES:
        return {"status": "error", "message": f"Invalid state_id: {state_id}. Must be 0 (off), 1 (on), 2 (auto), or 3 (dim)."}

    light_name = INTERIOR_LIGHT_ZONES[light_id]
    state_name = INTERIOR_LIGHT_STATES[state_id]

    # Basic logic for valid state transitions/combinations
    if state_id == 2 and light_id not in [1, 2, 3]: # Only dome/reading lights typically have 'auto'
        return {"status": "error", "message": f"Light '{light_name}' cannot be set to '{state_name}' state."}
    if state_id == 3 and light_id not in [1, 2, 3, 4, 5, 6]: # Only dimmable lights can be set to 'dim'
        return {"status": "error", "message": f"Light '{light_name}' cannot be set to '{state_name}' state. Use Set_Interior_Light_Brightness instead."}


    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"Interior light '{light_name}' set to '{state_name}'."}

# Input schema for the Set_Interior_Light_Brightness tool
SET_INTERIOR_LIGHT_BRIGHTNESS_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "light_id": {"type": "integer", "description": "ID of the interior light zone (e.g., 1 for dome lights)."},
        "brightness": {"type": "integer", "minimum": 0, "maximum": 100, "description": "Brightness level (0-100%)."}
    },
    "required": ["light_id", "brightness"],
}

@mcp.tool(name="Set_Interior_Light_Brightness",
          description="Sets the brightness level for a specified interior light zone (if supported).",
          # input_schema=SET_INTERIOR_LIGHT_BRIGHTNESS_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_interior_light_brightness(light_id: int, brightness: int) -> Dict[str, Any]:
    """
    Sets the brightness level for a specified interior light zone.

    Args:
        light_id (int): The ID of the interior light zone to control.
        brightness (int): The brightness level (0-100%).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate light_id
    if light_id not in INTERIOR_LIGHT_ZONES:
        return {"status": "error", "message": f"Invalid light_id: {light_id}. Available IDs are: {list(INTERIOR_LIGHT_ZONES.keys())}"}

    # Not all lights support brightness control (e.g., glove box, trunk are usually just on/off)
    if light_id in [7, 8]: # Glove box, trunk lights typically don't have brightness control
        return {"status": "error", "message": f"Brightness control is not applicable for '{INTERIOR_LIGHT_ZONES[light_id]}'."}

    # Validate brightness
    if not (0 <= brightness <= 100):
        return {"status": "error", "message": f"Invalid brightness: {brightness}. Must be between 0 and 100."}

    light_name = INTERIOR_LIGHT_ZONES[light_id]

    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"Interior light '{light_name}' brightness set to {brightness}%."}

# Input schema for the Set_Ambient_Light_Color tool
SET_AMBIENT_LIGHT_COLOR_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "light_id": {"type": "integer", "description": "ID of the ambient light zone (e.g., 4 for dashboard, 9 for all ambient)."},
        "color_id": {"type": "integer", "description": "ID of the color to set (e.g., 1 for red)."}
    },
    "required": ["light_id", "color_id"],
}

@mcp.tool(name="Set_Ambient_Light_Color",
          description="Sets the color of ambient lighting for a specified zone.",
          # input_schema=SET_AMBIENT_LIGHT_COLOR_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_ambient_light_color(light_id: int, color_id: int) -> Dict[str, Any]:
    """
    Sets the color of ambient lighting for a specified zone.

    Args:
        light_id (int): The ID of the ambient light zone to control.
        color_id (int): The ID of the color to set.

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate light_id - only ambient zones can have color
    if light_id not in [4, 5, 6]: # Ambient lighting zones
        # Allow 'all_interior_lights' if it's interpreted as applying to all ambient lights
        if light_id == 9:
            light_name = "all ambient lights"
        else:
            return {"status": "error", "message": f"Color control is only applicable for ambient lighting zones. Invalid light_id: {light_id}."}
    else:
        light_name = INTERIOR_LIGHT_ZONES[light_id]

    # Validate color_id
    if color_id not in AMBIENT_COLORS:
        return {"status": "error", "message": f"Invalid color_id: {color_id}. Available IDs are: {list(AMBIENT_COLORS.keys())}"}

    color_name = AMBIENT_COLORS[color_id]

    final_color_message = f"'{color_name}'"

    return {"status": "success", "message": f"Ambient light in '{light_name}' set to {final_color_message}."}


# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    