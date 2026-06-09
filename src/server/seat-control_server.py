#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for seat control
mcp = FastMCP("MCP Server to control vehicle seats, seat heating/cooling, and seat massage functions in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., seat zones, adjustment types, heating modes, massage types)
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
# Seat Control Definitions
# Defines the available seat zones with their corresponding IDs and names
SEAT_ZONES: Dict[int, str] = {
    1: "driver",
    2: "passenger",
    3: "rear_left",
    4: "rear_right"
}

# Defines the available seat adjustment types with their corresponding IDs and names
SEAT_ADJUSTMENTS: Dict[int, str] = {
    1: "forward",
    2: "backward",
    3: "up",
    4: "down",
    5: "recline_forward",
    6: "recline_backward",
    7: "lumbar_increase",
    8: "lumbar_decrease"
}

# Defines the available seat heating/cooling modes
SEAT_HEAT_COOL_MODES: Dict[int, str] = {
    0: "off",
    1: "heat",
    2: "cool"
}

# Defines the available seat massage types
SEAT_MASSAGE_TYPES: Dict[int, str] = {
    0: "off",
    1: "wave",
    2: "pulse",
    3: "shoulder",
    4: "lumbar",
    5: "full_body"
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Seat Control

@mcp.tool(name="List_Seat_Zones",
          description="Lists available seat zones with their IDs (e.g., 1=driver, 2=passenger).",
          output_schema=LIST_SCHEMA)
def list_seat_zones() -> Dict[str, object]:
    """
    Returns a list of all defined seat zones with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in SEAT_ZONES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Seat_Adjustments",
          description="Lists available seat adjustment types with their IDs.",
          output_schema=LIST_SCHEMA)
def list_seat_adjustments() -> Dict[str, object]:
    """
    Returns a list of all defined seat adjustment types with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in SEAT_ADJUSTMENTS.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Seat_Heat_Cool_Modes",
          description="Lists available seat heating/cooling modes with their IDs (0=off, 1=heat, 2=cool).",
          output_schema=LIST_SCHEMA)
def list_seat_heat_cool_modes() -> Dict[str, object]:
    """
    Returns a list of all defined seat heating/cooling modes with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in SEAT_HEAT_COOL_MODES.items()]
    return {"items": items, "count": len(items)}

@mcp.tool(name="List_Massage_Types",
          description="Lists available seat massage types with their IDs (0=off, 1=wave, 2=pulse, etc.).",
          output_schema=LIST_SCHEMA)
def list_massage_types() -> Dict[str, object]:
    """
    Returns a list of all defined seat massage types with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in SEAT_MASSAGE_TYPES.items()]
    return {"items": items, "count": len(items)}


# Input schema for the Adjust_Seat_Position tool
ADJUST_SEAT_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "seat_id": {"type": "integer", "description": "ID of the seat to adjust (e.g., 1 for driver)."},
        "adjustment_id": {"type": "integer", "description": "ID of the adjustment type (e.g., 1 for forward)."},
        "amount": {"type": "integer", "minimum": 1, "maximum": 10, "description": "Amount of adjustment (1-10 units)."}
    },
    "required": ["seat_id", "adjustment_id", "amount"],
}

# Output schema for the Adjust_Seat_Position tool, providing more detail than just status
ADJUST_SEAT_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["success", "error"]},
        "message": {"type": "string"},
        "seat_id": {"type": "integer"},
        "adjustment_id": {"type": "integer"},
        "amount": {"type": "integer"}
    },
    "required": ["status", "message", "seat_id", "adjustment_id", "amount"],
}

@mcp.tool(name="Adjust_Seat_Position",
          description="Adjusts the position of a specified seat by a given amount.",
          # input_schema=ADJUST_SEAT_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=ADJUST_SEAT_OUTPUT_SCHEMA)
def adjust_seat_position(seat_id: int, adjustment_id: int, amount: int) -> Dict[str, Any]:
    """
    Adjusts the position of a specified seat.

    Args:
        seat_id (int): The ID of the seat to adjust.
        adjustment_id (int): The ID of the adjustment type (e.g., forward, recline).
        amount (int): The amount of adjustment, typically a step or unit (1-10).

    Returns:
        Dict[str, Any]: A detailed status dictionary including the command parameters.
    """
    # Validate seat_id
    if seat_id not in SEAT_ZONES:
        return {
            "status": "error",
            "message": f"Invalid seat_id: {seat_id}. Available IDs are: {list(SEAT_ZONES.keys())}",
            "seat_id": seat_id, "adjustment_id": adjustment_id, "amount": amount
        }

    # Validate adjustment_id
    if adjustment_id not in SEAT_ADJUSTMENTS:
        return {
            "status": "error",
            "message": f"Invalid adjustment_id: {adjustment_id}. Available IDs are: {list(SEAT_ADJUSTMENTS.keys())}",
            "seat_id": seat_id, "adjustment_id": adjustment_id, "amount": amount
        }

    # Validate amount
    if not (1 <= amount <= 10):
        return {
            "status": "error",
            "message": f"Invalid amount: {amount}. Must be between 1 and 10.",
            "seat_id": seat_id, "adjustment_id": adjustment_id, "amount": amount
        }

    seat_name = SEAT_ZONES[seat_id]
    adjustment_name = SEAT_ADJUSTMENTS[adjustment_id]

    # In the real system, this is where one would interface with the actual vehicle hardware
    # For this example, we just return a success message.
    return {
        "status": "success",
        "message": f"Seat '{seat_name}' adjusted '{adjustment_name}' by {amount} units.",
        "seat_id": seat_id,
        "adjustment_id": adjustment_id,
        "amount": amount
    }

# Input schema for the Toggle_Seat_Heating_Cooling tool
TOGGLE_SEAT_HEAT_COOL_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "seat_id": {"type": "integer", "description": "ID of the seat (e.g., 1 for driver)."},
        "mode_id": {"type": "integer", "enum": [0, 1, 2], "description": "Mode ID (0=off, 1=heat, 2=cool)."},
        "level": {"type": "integer", "minimum": 0, "maximum": 3, "description": "Heating/Cooling level (0-3)."}
    },
    "required": ["seat_id", "mode_id", "level"],
}

@mcp.tool(name="Toggle_Seat_Heating_Cooling",
          description="Turns seat heating or cooling on/off for a specified seat and level.",
          # input_schema=TOGGLE_SEAT_HEAT_COOL_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def toggle_seat_heating_cooling(seat_id: int, mode_id: int, level: int) -> Dict[str, Any]:
    """
    Controls the heating or cooling for a specified seat.

    Args:
        seat_id (int): The ID of the seat to control.
        mode_id (int): The mode for heating/cooling (0=off, 1=heat, 2=cool).
        level (int): The intensity level (0-3). 0 means off if mode is heat/cool, or simply off.

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate seat_id
    if seat_id not in SEAT_ZONES:
        return {"status": "error", "message": f"Invalid seat_id: {seat_id}. Available IDs are: {list(SEAT_ZONES.keys())}"}

    # Validate mode_id
    if mode_id not in SEAT_HEAT_COOL_MODES:
        return {"status": "error", "message": f"Invalid mode_id: {mode_id}. Must be 0 (off), 1 (heat), or 2 (cool)."}

    # Validate level
    if not (0 <= level <= 3):
        return {"status": "error", "message": f"Invalid level: {level}. Must be between 0 and 3."}

    seat_name = SEAT_ZONES[seat_id]
    mode_name = SEAT_HEAT_COOL_MODES[mode_id]

    if mode_id == 0: # If mode is 'off'
        return {"status": "success", "message": f"Seat '{seat_name}' heating/cooling turned off."}
    else:
        return {"status": "success", "message": f"Seat '{seat_name}' {mode_name}ing set to level {level}."}

# Input schema for the Toggle_Seat_Massage tool
TOGGLE_SEAT_MASSAGE_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "seat_id": {"type": "integer", "description": "ID of the seat (e.g., 1 for driver)."},
        "massage_type_id": {"type": "integer", "enum": list(SEAT_MASSAGE_TYPES.keys()), "description": "ID of the massage type (0=off, 1=wave, etc.)."},
        "level": {"type": "integer", "minimum": 0, "maximum": 5, "description": "Massage intensity level (0-5)."}
    },
    "required": ["seat_id", "massage_type_id", "level"],
}

@mcp.tool(name="Toggle_Seat_Massage",
          description="Activates or deactivates a specific massage type for a specified seat and intensity level.",
          # input_schema=TOGGLE_SEAT_MASSAGE_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def toggle_seat_massage(seat_id: int, massage_type_id: int, level: int) -> Dict[str, Any]:
    """
    Controls the massage function for a specified seat.

    Args:
        seat_id (int): The ID of the seat to control.
        massage_type_id (int): The ID of the massage type (0=off, 1=wave, 2=pulse, etc.).
        level (int): The intensity level for the massage (0-5). 0 means off if massage_type_id is not 0.

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate seat_id
    if seat_id not in SEAT_ZONES:
        return {"status": "error", "message": f"Invalid seat_id: {seat_id}. Available IDs are: {list(SEAT_ZONES.keys())}"}

    # Validate massage_type_id
    if massage_type_id not in SEAT_MASSAGE_TYPES:
        return {"status": "error", "message": f"Invalid massage_type_id: {massage_type_id}. Available IDs are: {list(SEAT_MASSAGE_TYPES.keys())}"}

    # Validate level
    if not (0 <= level <= 5):
        return {"status": "error", "message": f"Invalid level: {level}. Must be between 0 and 5."}

    seat_name = SEAT_ZONES[seat_id]
    massage_type_name = SEAT_MASSAGE_TYPES[massage_type_id]

    if massage_type_id == 0 or level == 0: # If mode is 'off' or level is 0
        return {"status": "success", "message": f"Seat '{seat_name}' massage turned off."}
    else:
        return {"status": "success", "message": f"Seat '{seat_name}' {massage_type_name} massage activated at level {level}."}


# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    