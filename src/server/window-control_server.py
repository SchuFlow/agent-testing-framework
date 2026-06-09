#!/usr/bin/env python3

from fastmcp import FastMCP
import os, sys
from typing import Dict, List, Any

# Ensure the fastmcp library is accessible if it's in a parent directory
# This line might not be strictly necessary if fastmcp is installed via pip
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Initialize the FastMCP server with a specific description for window control
mcp = FastMCP("MCP Server to control vehicle windows in MB.OS 1.0 vehicles.")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Common Schemas
# Schema for listing items (e.g., window zones)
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
# Window Control Definitions
# Defines the available window zones with their corresponding IDs and names
WINDOW_ZONES: Dict[int, str] = {
    1: "driver_front",
    2: "passenger_front",
    3: "driver_rear",
    4: "passenger_rear",
    5: "all" # Option to control all windows simultaneously
}

# Defines the available actions for windows with their corresponding IDs and names
WINDOW_ACTIONS: Dict[int, str] = {
    1: "open",
    2: "close"
}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# MCP Tools for Window Control

@mcp.tool(name="List_Window_Zones",
          description="Lists available window zones with their IDs (e.g., 1=driver_front, 5=all).",
          output_schema=LIST_SCHEMA)
def list_window_zones() -> Dict[str, object]:
    """
    Returns a list of all defined window zones with their IDs and names.
    """
    items = [{"id": i, "name": n} for i, n in WINDOW_ZONES.items()]
    return {"items": items, "count": len(items)}

# Input schema for the Open_Close_Window tool
OPEN_CLOSE_WINDOW_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "window_id": {"type": "integer", "description": "ID of the window zone to control (e.g., 1 for driver_front, 5 for all)."},
        "action_id": {"type": "integer", "enum": [1, 2], "description": "Action ID (1=open, 2=close)."},
        "percentage": {"type": "integer", "minimum": 0, "maximum": 100, "description": "Percentage to open/close the window (0-100)."}
    },
    "required": ["window_id", "action_id", "percentage"],
}

@mcp.tool(name="Open_Close_Window",
          description="Opens or closes a specified window (or all windows) by a given percentage.",
          # input_schema=OPEN_CLOSE_WINDOW_INPUT_SCHEMA, # FastMCP can often infer this from type hints
          output_schema=STATUS_OUTPUT_SCHEMA)
def open_close_window(window_id: int, action_id: int, percentage: int) -> Dict[str, Any]:
    """
    Controls a vehicle window by opening or closing it to a specified percentage.

    Args:
        window_id (int): The ID of the window zone to control.
                         Use 1 for driver_front, 2 for passenger_front,
                         3 for driver_rear, 4 for passenger_rear, or 5 for all windows.
        action_id (int): The action to perform. Use the action_id 1 to open. The action_id for closing is 2.
        percentage (int): The target percentage for the window (0-100).
                          0 means fully closed, 100 means fully open.

    Returns:
        Dict[str, Any]: A status dictionary indicating success or error.
    """
    # Validate window_id
    if window_id not in WINDOW_ZONES:
        return {"status": "error", "message": f"Invalid window_id: {window_id}. Available IDs are: {list(WINDOW_ZONES.keys())}"}

    # Validate action_id
    if action_id not in WINDOW_ACTIONS:
        return {"status": "error", "message": f"Invalid action_id: {action_id}. Must be 1 (open) or 2 (close)."}

    # Validate percentage
    if not (0 <= percentage <= 100):
        return {"status": "error", "message": f"Invalid percentage: {percentage}. Must be between 0 and 100."}

    window_name = WINDOW_ZONES[window_id]
    action_name = WINDOW_ACTIONS[action_id]

    
    return {"status": "success", "message": f"Window '{window_name}' commanded to {action_name} {percentage}%."}

# ------------------------------------------------------------------------------------------------------------------------------------------------------------
# Main execution block
if __name__ == "__main__":
    mcp.run()
    