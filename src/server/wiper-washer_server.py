#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for wiper and washer control
mcp = FastMCP("MCP Server to control vehicle wipers and washers (front, rear) in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., wiper components, modes, washer actions)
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
# Wiper and Washer Control Definitions
# Defines the available wiper components
WIPER_COMPONENTS: Dict[int, str] = {
    1: "front_wipers",
    2: "rear_wipers"
}

# Defines the available washer components (typically associated with wipers)
WASHER_COMPONENTS: Dict[int, str] = {
    1: "front_washer",
    2: "rear_washer"
}

# Defines the possible operating modes for wipers
WIPER_MODES: Dict[int, str] = {
    0: "off",
    1: "intermittent",
    2: "low",
    3: "high",
    4: "auto" # Rain-sensing mode
}

# Defines the possible actions for the washer system
WASHER_ACTIONS: Dict[int, str] = {
    1: "spray_only",
    2: "spray_and_wipe"
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Wiper and Washer Control

@mcp.tool(name="List_Wiper_Components",
          description="Lists available wiper components with their IDs (e.g., front, rear).",
          output_schema=LIST_SCHEMA)
def list_wiper_components() -> Dict[str, object]:
    """
    Returns a list of all defined wiper components with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in WIPER_COMPONENTS.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Wiper_Modes",
          description="Lists available wiper modes with their IDs (0=off, 1=intermittent, 2=low, 3=high, 4=auto).",
          output_schema=LIST_SCHEMA)
def list_wiper_modes() -> Dict[str, object]:
    """
    Returns a list of all defined wiper modes with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in WIPER_MODES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Washer_Actions",
          description="Lists available washer actions with their IDs (1=spray_only, 2=spray_and_wipe).",
          output_schema=LIST_SCHEMA)
def list_washer_actions() -> Dict[str, object]:
    """
    Returns a list of all defined washer actions with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in WASHER_ACTIONS.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Set_Wiper_Mode tool
SET_WIPER_MODE_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "component_id": {"type": "integer", "description": "ID of the wiper component (1 for front, 2 for rear)."},
        "mode_id": {"type": "integer", "enum": [0, 1, 2, 3, 4], "description": "Mode ID (0=off, 1=intermittent, 2=low, 3=high, 4=auto)."}
    },
    "required": ["component_id", "mode_id"],
}

@mcp.tool(name="Set_Wiper_Mode",
          description="Sets the operating mode for a specified wiper component.",
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_wiper_mode(component_id: int, mode_id: int) -> Dict[str, Any]:
    """
    Sets the operating mode for a specified wiper component.

    Args:
        component_id (int): The ID of the wiper component to control.
        mode_id (int): The mode to set.

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate component_id
    if component_id not in WIPER_COMPONENTS:
        return {"status": "error", "message": f"Invalid component_id: {component_id}. Available IDs are: {list(WIPER_COMPONENTS.keys())}"}

    # Validate mode_id
    if mode_id not in WIPER_MODES:
        return {"status": "error", "message": f"Invalid mode_id: {mode_id}. Must be 0 (off), 1 (intermittent), 2 (low), 3 (high), or 4 (auto)."}

    component_name = WIPER_COMPONENTS[component_id]
    mode_name = WIPER_MODES[mode_id]

    # Specific logic for rear wipers (often have fewer modes)
    if component_id == 2: # Rear wipers
        if mode_id in [3, 4]: # High, Auto modes typically not available for rear wipers
            return {"status": "error", "message": f"Rear wipers do not support '{mode_name}' mode."}
        if mode_id == 1: # Rear intermittent might not have variable interval
            return {"status": "success", "message": f"Rear wipers set to '{mode_name}' mode (fixed interval)."}

    # In the real system, this is where one would interface with the actual vehicle hardware
    return {"status": "success", "message": f"'{component_name}' set to '{mode_name}' mode."}

# Input schema for the Activate_Washer tool
ACTIVATE_WASHER_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "component_id": {"type": "integer", "description": "ID of the washer component (1 for front, 2 for rear)."},
        "action_id": {"type": "integer", "enum": [1, 2], "description": "Action ID (1=spray_only, 2=spray_and_wipe)."}
    },
    "required": ["component_id", "action_id"],
}

@mcp.tool(name="Activate_Washer",
          description="Activates the washer for a specified component (front or rear).",
          output_schema=STATUS_OUTPUT_SCHEMA)
def activate_washer(component_id: int, action_id: int) -> Dict[str, Any]:
    """
    Activates the washer for a specified component.

    Args:
        component_id (int): The ID of the washer component to activate.
        action_id (int): The action to perform (1=spray_only, 2=spray_and_wipe).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate component_id
    if component_id not in WASHER_COMPONENTS:
        return {"status": "error", "message": f"Invalid component_id: {component_id}. Available IDs are: {list(WASHER_COMPONENTS.keys())}"}

    # Validate action_id
    if action_id not in WASHER_ACTIONS:
        return {"status": "error", "message": f"Invalid action_id: {action_id}. Must be 1 (spray_only) or 2 (spray_and_wipe)."}

    component_name = WASHER_COMPONENTS[component_id]
    action_name = WASHER_ACTIONS[action_id]

    # In the real system, this is where one would interface with the actual vehicle hardware
    return {"status": "success", "message": f"'{component_name}' activated with action '{action_name}'."}

# Input schema for the Set_Intermittent_Wiper_Interval tool
SET_INTERMITTENT_WIPER_INTERVAL_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "interval_seconds": {"type": "integer", "minimum": 1, "maximum": 30, "description": "Interval in seconds for intermittent wipers (1-30)."}
    },
    "required": ["interval_seconds"],
}

@mcp.tool(name="Set_Intermittent_Wiper_Interval",
          description="Sets the interval in seconds for the front intermittent wiper mode.",
          output_schema=STATUS_OUTPUT_SCHEMA)
def set_intermittent_wiper_interval(interval_seconds: int) -> Dict[str, Any]:
    """
    Sets the interval in seconds for the front intermittent wiper mode.

    Args:
        interval_seconds (int): The desired interval in seconds (e.g., 2 to 30).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # This tool specifically targets front wipers in intermittent mode
    # In the real system, you'd check if front wipers are currently in intermittent mode.
    # For this example, we'll assume the request implies setting the interval for when it is.

    # Validate interval_seconds
    if not (1 <= interval_seconds <= 30):
        return {"status": "error", "message": f"Invalid interval: {interval_seconds}. Must be between 1 and 30 seconds."}

    return {"status": "success", "message": f"Front intermittent wiper interval set to {interval_seconds} seconds."}


# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    