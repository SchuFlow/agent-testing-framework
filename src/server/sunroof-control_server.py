#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for sunroof control
mcp = FastMCP("MCP Server to control vehicle sunroof (main panel, sunshade) in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., sunroof components, states)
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
# Sunroof Control Definitions
# Defines the available sunroof components with their corresponding IDs and names
SUNROOF_COMPONENTS: Dict[int, str] = {
    1: "main_panel",
    2: "sunshade",
    3: "all_sunroof_components" # For combined operations (e.g., open/close all)
}

# Defines the possible states for sunroof components
SUNROOF_STATES: Dict[int, str] = {
    0: "closed",
    1: "open",
    2: "tilted", # Typically for main panel only (vent position)
    3: "vent" # Similar to tilted, sometimes used interchangeably or as a specific preset
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Sunroof Control

@mcp.tool(name="List_Sunroof_Components",
          description="Lists available sunroof components with their IDs.",
          output_schema=LIST_SCHEMA)
def list_sunroof_components() -> Dict[str, object]:
    """
    Returns a list of all defined sunroof components with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in SUNROOF_COMPONENTS.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Sunroof_States",
          description="Lists available sunroof states with their IDs (0=closed, 1=open, 2=tilted, 3=vent).",
          output_schema=LIST_SCHEMA)
def list_sunroof_states() -> Dict[str, object]:
    """
    Returns a list of all defined sunroof states with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in SUNROOF_STATES.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Set_Sunroof_State tool
SET_SUNROOF_STATE_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "component_id": {"type": "integer", "description": "ID of the sunroof component (e.g., 1 for main panel, 2 for sunshade, 3 for all)."},
        "state_id": {"type": "integer", "enum": [0, 1, 2, 3], "description": "State ID (0=closed, 1=open, 2=tilted, 3=vent)."}
    },
    "required": ["component_id", "state_id"],
}

@mcp.tool(name="Set_Sunroof_State",
          description="Sets a predefined state (closed, open, tilted, vent) for a specified sunroof component.",
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_sunroof_state(component_id: int, state_id: int) -> Dict[str, Any]:
    """
    Sets the state for a specified sunroof component.

    Args:
        component_id (int): The ID of the sunroof component to control.
        state_id (int): The state to set (0=closed, 1=open, 2=tilted, 3=vent).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate component_id
    if component_id not in SUNROOF_COMPONENTS:
        return {"status": "error", "message": f"Invalid component_id: {component_id}. Available IDs are: {list(SUNROOF_COMPONENTS.keys())}"}

    # Validate state_id
    if state_id not in SUNROOF_STATES:
        return {"status": "error", "message": f"Invalid state_id: {state_id}. Must be 0 (closed), 1 (open), 2 (tilted), or 3 (vent)."}

    component_name = SUNROOF_COMPONENTS[component_id]
    state_name = SUNROOF_STATES[state_id]

    # Basic logic for valid state transitions/combinations
    if state_id in [2, 3] and component_id == 2: # Sunshade cannot be tilted or vented
        return {"status": "error", "message": f"Sunshade cannot be set to '{state_name}' state."}
    if state_id in [2, 3] and component_id == 3: # 'All' components cannot be tilted or vented as sunshade doesn't support it
        return {"status": "error", "message": f"Cannot set 'all sunroof components' to '{state_name}' state. Please control the main panel separately for tilt/vent."}

    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"Sunroof component '{component_name}' set to '{state_name}'."}

# Input schema for the Set_Sunroof_Position tool
SET_SUNROOF_POSITION_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "component_id": {"type": "integer", "description": "ID of the sunroof component (1 for main panel, 2 for sunshade)."},
        "position": {"type": "integer", "minimum": 0, "maximum": 100, "description": "Open percentage (0=closed, 100=fully open)."}
    },
    "required": ["component_id", "position"],
}

@mcp.tool(name="Set_Sunroof_Position",
          description="Sets the open percentage for a specified sunroof component (main panel or sunshade).",
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_sunroof_position(component_id: int, position: int) -> Dict[str, Any]:
    """
    Sets the open percentage for a specified sunroof component.

    Args:
        component_id (int): The ID of the sunroof component to control (1 for main panel, 2 for sunshade).
        position (int): The open percentage (0-100%).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate component_id - only main panel and sunshade support percentage control
    if component_id not in [1, 2]:
        return {"status": "error", "message": f"Invalid component_id: {component_id}. Only main panel (1) and sunshade (2) support percentage control."}

    # Validate position
    if not (0 <= position <= 100):
        return {"status": "error", "message": f"Invalid position: {position}. Must be between 0 and 100."}

    component_name = SUNROOF_COMPONENTS[component_id]

    return {"status": "success", "message": f"Sunroof component '{component_name}' set to {position}% open."}


# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    