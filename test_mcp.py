#!/usr/bin/env python3
"""
Test script for the Surf Progress MCP Server
Adds sample data and tests the MCP functionality
"""

import asyncio
import json
from datetime import datetime, timedelta
from surf_mcp_server import mcp
from surf_sessions import list_sessions


async def add_sample_data():
    """Add some sample surf sessions for testing"""

    # Sample sessions with varied data
    sample_sessions = [
        {
            "date": "2024-09-01",
            "location": "Malibu",
            "wave_height": 3.5,
            "wave_period": 12.0,
            "wind_speed": 8.0,
            "wind_direction": "SW",
            "board_length": 6.2,
            "board_type": "shortboard",
            "num_rights": 8,
            "num_lefts": 5,
            "num_wipeouts": 3,
            "session_length": 120,
            "notes": "Great morning session, clean waves"
        },
        {
            "date": "2024-09-05",
            "location": "Manhattan Beach",
            "wave_height": 2.0,
            "wave_period": 8.0,
            "wind_speed": 12.0,
            "wind_direction": "W",
            "board_length": 9.0,
            "board_type": "longboard",
            "num_rights": 6,
            "num_lefts": 4,
            "num_wipeouts": 1,
            "session_length": 90,
            "notes": "Small but fun waves, good for practice"
        },
        {
            "date": "2024-09-10",
            "location": "Malibu",
            "wave_height": 5.0,
            "wave_period": 15.0,
            "wind_speed": 5.0,
            "wind_direction": "E",
            "board_length": 6.2,
            "board_type": "shortboard",
            "num_rights": 12,
            "num_lefts": 8,
            "num_wipeouts": 5,
            "session_length": 150,
            "notes": "Bigger swell, challenging but rewarding"
        },
        {
            "date": "2024-09-15",
            "location": "El Segundo",
            "wave_height": 4.0,
            "wave_period": 11.0,
            "wind_speed": 10.0,
            "wind_direction": "SW",
            "board_length": 7.5,
            "board_type": "funboard",
            "num_rights": 7,
            "num_lefts": 6,
            "num_wipeouts": 2,
            "session_length": 105,
            "notes": "Tried the funboard, felt stable"
        }
    ]

    print("Adding sample surf sessions...")

    for session in sample_sessions:
        result = await mcp.call_tool("add_surf_session", session)
        print(f"Added session: {result}")

    print(f"\nTotal sessions in database: {len(list_sessions())}")


async def test_mcp_tools():
    """Test various MCP tools"""

    print("\n" + "="*50)
    print("TESTING MCP TOOLS")
    print("="*50)

    # Test getting all sessions
    print("\n1. Getting all surf sessions:")
    all_sessions = await mcp.call_tool("get_all_surf_sessions", {})
    # Extract actual data from MCP response
    if isinstance(all_sessions, tuple) and len(all_sessions) == 2:
        all_sessions = all_sessions[1]  # Get the actual result data
    print(f"Found {len(all_sessions)} sessions")

    # Test location query
    print("\n2. Sessions at Malibu:")
    malibu_sessions = await mcp.call_tool("query_surf_sessions_by_location", {"location": "Malibu"})
    if isinstance(malibu_sessions, tuple) and len(malibu_sessions) == 2:
        malibu_sessions = malibu_sessions[1]
    print(f"Found {len(malibu_sessions)} sessions at Malibu")

    # Test date range query
    print("\n3. Sessions in September 2024:")
    date_range_sessions = await mcp.call_tool("query_surf_sessions_by_date_range", {
        "start_date": "2024-09-01",
        "end_date": "2024-09-30"
    })
    if isinstance(date_range_sessions, tuple) and len(date_range_sessions) == 2:
        date_range_sessions = date_range_sessions[1]
    print(f"Found {len(date_range_sessions)} sessions in September")

    # Test progress analysis
    print("\n4. Surf Progress Analysis:")
    progress = await mcp.call_tool("analyze_surf_progress", {})
    if isinstance(progress, tuple) and len(progress) == 2:
        progress = progress[1]
    print(json.dumps(progress, indent=2))

    # Test performance by conditions
    print("\n5. Performance by Wave Conditions:")
    conditions_perf = await mcp.call_tool("get_performance_by_conditions", {})
    if isinstance(conditions_perf, tuple) and len(conditions_perf) == 2:
        conditions_perf = conditions_perf[1]
    print(json.dumps(conditions_perf, indent=2))

    # Test equipment performance
    print("\n6. Equipment Performance:")
    equipment_perf = await mcp.call_tool("get_equipment_performance", {})
    if isinstance(equipment_perf, tuple) and len(equipment_perf) == 2:
        equipment_perf = equipment_perf[1]
    print(json.dumps(equipment_perf, indent=2))


async def main():
    """Main test function"""
    print("Surf Progress MCP Server Test")
    print("="*40)

    # Check current sessions
    current_sessions = list_sessions()
    print(f"Current sessions in database: {len(current_sessions)}")

    # Add sample data if database is empty
    if len(current_sessions) == 0:
        await add_sample_data()
    else:
        print("Database already has sessions, skipping sample data insertion")

    # Test MCP tools
    await test_mcp_tools()

    print("\n" + "="*50)
    print("MCP Server is ready!")
    print("="*50)
    print("\nTo use this MCP server with an LLM:")
    print("1. Make sure your virtual environment is activated")
    print("2. Run: python surf_mcp_server.py")
    print("3. Configure your LLM client to connect to this MCP server")


if __name__ == "__main__":
    asyncio.run(main())
