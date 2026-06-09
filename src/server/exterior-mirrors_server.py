#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for exterior mirror control
mcp = FastMCP("MCP Server to control vehicle exterior mirrors in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., mirror zones, adjustment types)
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
# Exterior Mirror Control Definitions
# Defines the available mirror zones with their corresponding IDs and names
MIRROR_ZONES: Dict[int, str] = {
    1: "left",
    2: "right",
    3: "both" # Option to control both mirrors simultaneously
}

# Defines the available mirror adjustment types for position
MIRROR_ADJUSTMENTS: Dict[int, str] = {
    1: "up",
    2: "down",
    3: "left",
    4: "right"
}

# Defines actions for folding/unfolding mirrors
MIRROR_FOLD_ACTIONS: Dict[int, str] = {
    1: "fold",
    2: "unfold"
}

# Defines states for mirror heating
MIRROR_HEAT_STATES: Dict[int, str] = {
    0: "off",
    1: "on"
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Exterior Mirror Control

@mcp.tool(name="List_Mirror_Zones",
          description="Lists available exterior mirror zones with their IDs (1=left, 2=right, 3=both).",
          output_schema=LIST_SCHEMA)
def list_mirror_zones() -> Dict[str, object]:
    """
    Returns a list of all defined exterior mirror zones with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in MIRROR_ZONES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Mirror_Adjustments",
          description="Lists available mirror adjustment types with their IDs (1=up, 2=down, 3=left, 4=right).",
          output_schema=LIST_SCHEMA)
def list_mirror_adjustments() -> Dict[str, object]:
    """
    Returns a list of all defined mirror adjustment types with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in MIRROR_ADJUSTMENTS.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Mirror_Fold_Actions",
          description="Lists available mirror fold actions with their IDs (1=fold, 2=unfold).",
          output_schema=LIST_SCHEMA)
def list_mirror_fold_actions() -> Dict[str, object]:
    """
    Returns a list of all defined mirror fold actions with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in MIRROR_FOLD_ACTIONS.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Mirror_Heat_States",
          description="Lists available mirror heating states with their IDs (0=off, 1=on).",
          output_schema=LIST_SCHEMA)
def list_mirror_heat_states() -> Dict[str, object]:
    """
    Returns a list of all defined mirror heating states with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in MIRROR_HEAT_STATES.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Adjust_Mirror_Position tool
ADJUST_MIRROR_POSITION_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "mirror_id": {"type": "integer", "description": "ID of the mirror zone to adjust (e.g., 1 for left, 2 for right)."},
        "adjustment_id": {"type": "integer", "description": "ID of the adjustment type (e.g., 1 for up, 3 for left)."},
        "amount": {"type": "integer", "minimum": 1, "maximum": 10, "description": "Amount of adjustment (1-10 units)."}
    },
    "required": ["mirror_id", "adjustment_id", "amount"],
}

@mcp.tool(name="Adjust_Mirror_Position",
          description="Adjusts the position of a specified exterior mirror by a given amount.",
          # input_schema=ADJUST_MIRROR_POSITION_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def adjust_mirror_position(mirror_id: int, adjustment_id: int, amount: int) -> Dict[str, Any]:
    """
    Adjusts the position of a specified exterior mirror.

    Args:
        mirror_id (int): The ID of the mirror zone to adjust.
        adjustment_id (int): The ID of the adjustment type (e.g., up, down, left, right).
        amount (int): The amount of adjustment, typically a step or unit (1-10).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate mirror_id
    if mirror_id not in MIRROR_ZONES:
        return {"status": "error", "message": f"Invalid mirror_id: {mirror_id}. Available IDs are: {list(MIRROR_ZONES.keys())}"}
    if mirror_id == 3: # 'both' is not typically used for precise position adjustment
        return {"status": "error", "message": f"Cannot adjust position for 'both' mirrors simultaneously. Please specify 'left' or 'right'."}

    # Validate adjustment_id
    if adjustment_id not in MIRROR_ADJUSTMENTS:
        return {"status": "error", "message": f"Invalid adjustment_id: {adjustment_id}. Available IDs are: {list(MIRROR_ADJUSTMENTS.keys())}"}

    # Validate amount
    if not (1 <= amount <= 10):
        return {"status": "error", "message": f"Invalid amount: {amount}. Must be between 1 and 10."}

    mirror_name = MIRROR_ZONES[mirror_id]
    adjustment_name = MIRROR_ADJUSTMENTS[adjustment_id]

    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"'{mirror_name}' mirror adjusted '{adjustment_name}' by {amount} units."}

# Input schema for the Fold_Unfold_Mirrors tool
FOLD_UNFOLD_MIRRORS_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "mirror_id": {"type": "integer", "description": "ID of the mirror zone (e.g., 1 for left, 3 for both)."},
        "action_id": {"type": "integer", "enum": [1, 2], "description": "Action ID (1=fold, 2=unfold)."}
    },
    "required": ["mirror_id", "action_id"],
}

@mcp.tool(name="Fold_Unfold_Mirrors",
          description="Folds or unfolds specified exterior mirrors.",
          # input_schema=FOLD_UNFOLD_MIRRORS_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def fold_unfold_mirrors(mirror_id: int, action_id: int) -> Dict[str, Any]:
    """
    Folds or unfolds specified exterior mirrors.

    Args:
        mirror_id (int): The ID of the mirror zone to control (1=left, 2=right, 3=both).
        action_id (int): The action to perform (1=fold, 2=unfold).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate mirror_id
    if mirror_id not in MIRROR_ZONES:
        return {"status": "error", "message": f"Invalid mirror_id: {mirror_id}. Available IDs are: {list(MIRROR_ZONES.keys())}"}

    # Validate action_id
    if action_id not in MIRROR_FOLD_ACTIONS:
        return {"status": "error", "message": f"Invalid action_id: {action_id}. Must be 1 (fold) or 2 (unfold)."}

    mirror_name = MIRROR_ZONES[mirror_id]
    action_name = MIRROR_FOLD_ACTIONS[action_id]

    return {"status": "success", "message": f"'{mirror_name}' mirror(s) commanded to {action_name}."}

# Input schema for the Toggle_Mirror_Heating tool
TOGGLE_MIRROR_HEATING_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "mirror_id": {"type": "integer", "description": "ID of the mirror zone (e.g., 1 for left, 3 for both)."},
        "state_id": {"type": "integer", "enum": [0, 1], "description": "State ID (0=off, 1=on)."}
    },
    "required": ["mirror_id", "state_id"],
}

@mcp.tool(name="Toggle_Mirror_Heating",
          description="Turns heating on or off for specified exterior mirrors.",
          # input_schema=TOGGLE_MIRROR_HEATING_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def toggle_mirror_heating(mirror_id: int, state_id: int) -> Dict[str, Any]:
    """
    Turns heating on or off for specified exterior mirrors.

    Args:
        mirror_id (int): The ID of the mirror zone to control (1=left, 2=right, 3=both).
        state_id (int): The state to set (0=off, 1=on).

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate mirror_id
    if mirror_id not in MIRROR_ZONES:
        return {"status": "error", "message": f"Invalid mirror_id: {mirror_id}. Available IDs are: {list(MIRROR_ZONES.keys())}"}

    # Validate state_id
    if state_id not in MIRROR_HEAT_STATES:
        return {"status": "error", "message": f"Invalid state_id: {state_id}. Must be 0 (off) or 1 (on)."}

    mirror_name = MIRROR_ZONES[mirror_id]
    state_name = MIRROR_HEAT_STATES[state_id]

    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {"status": "success", "message": f"Heating for '{mirror_name}' mirror(s) turned {state_name}."}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    