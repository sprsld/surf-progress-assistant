"""
MCP Server for Surf Session Tracking and Progress Analysis

This server provides tools for LLMs to interact with surf session data,
analyze progress, and provide insights about surfing performance.
"""

import uuid
import logging
import sys
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
import json
import sqlite3
from dataclasses import dataclass

from mcp.server.fastmcp import FastMCP
from surf_sessions import (
    add_session, list_sessions, get_session, query_sessions, DB_PATH
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        # Send logs to stderr so they don't interfere with MCP protocol
        logging.StreamHandler(sys.stderr),
        logging.FileHandler('surf_mcp_server.log')  # Also log to file
    ]
)
logger = logging.getLogger("surf-mcp-server")

mcp = FastMCP("surf-progress-assistant")
logger.info("Surf Progress Assistant MCP Server initializing...")


@dataclass
class SurfSession:
    """Data class for surf session structure"""
    session_id: str
    date: str
    location: str
    wave_height: float
    wave_period: float
    wind_speed: float
    wind_direction: str
    board_length: float
    board_type: str
    num_rights: int
    num_lefts: int
    num_wipeouts: int
    session_length: int
    notes: str = ""


@mcp.tool()
async def add_surf_session(
    date: str,
    location: str,
    wave_height: float,
    wave_period: float,
    wind_speed: float,
    wind_direction: str,
    board_length: float,
    board_type: str,
    num_rights: int,
    num_lefts: int,
    num_wipeouts: int,
    session_length: int,
    notes: str = ""
) -> dict[str, Any]:
    """
    Add a new surf session to the database.

    Args:
        date: Session date in YYYY-MM-DD format
        location: Surf spot location
        wave_height: Wave height in feet
        wave_period: Wave period in seconds
        wind_speed: Wind speed in mph
        wind_direction: Wind direction (N, NE, E, SE, S, SW, W, NW)
        board_length: Board length in feet
        board_type: Type of surfboard (shortboard, longboard, funboard, etc.)
        num_rights: Number of right-hand waves caught
        num_lefts: Number of left-hand waves caught
        num_wipeouts: Number of wipeouts
        session_length: Session duration in minutes
        notes: Optional notes about the session

    Returns:
        Dictionary with session_id and confirmation message
    """
    logger.info(
        f"Adding new surf session: {date} at {location}, {wave_height}ft waves")

    session_id = str(uuid.uuid4())

    session_data = {
        'session_id': session_id,
        'date': date,
        'location': location,
        'wave_height': wave_height,
        'wave_period': wave_period,
        'wind_speed': wind_speed,
        'wind_direction': wind_direction,
        'board_length': board_length,
        'board_type': board_type,
        'num_rights': num_rights,
        'num_lefts': num_lefts,
        'num_wipeouts': num_wipeouts,
        'session_length': session_length,
        'notes': notes
    }

    try:
        add_session(session_data)
        total_waves = num_rights + num_lefts
        logger.info(
            f"Successfully added session {session_id}: {total_waves} waves caught, {num_wipeouts} wipeouts")

        return {
            'session_id': session_id,
            'message': f'Successfully added surf session for {date} at {location}',
            'total_waves': total_waves
        }
    except Exception as e:
        logger.error(f"Error adding surf session: {e}")
        raise


@mcp.tool()
async def get_all_surf_sessions() -> List[Dict[str, Any]]:
    """
    Retrieve all surf sessions from the database.

    Returns:
        List of all surf sessions with their complete data
    """
    logger.info("Retrieving all surf sessions")
    try:
        sessions = list_sessions()
        logger.info(f"Retrieved {len(sessions)} surf sessions")
        return sessions
    except Exception as e:
        logger.error(f"Error retrieving all sessions: {e}")
        raise


@mcp.tool()
async def get_surf_session_by_id(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a specific surf session by its ID.

    Args:
        session_id: The unique identifier for the surf session

    Returns:
        Dictionary containing the session data, or None if not found
    """
    session = get_session(session_id)
    return session


@mcp.tool()
async def query_surf_sessions_by_location(location: str) -> List[Dict[str, Any]]:
    """
    Find all surf sessions at a specific location.

    Args:
        location: The surf spot location to search for

    Returns:
        List of surf sessions at the specified location
    """
    logger.info(f"Querying sessions by location: {location}")
    try:
        sessions = query_sessions({'location': location})
        logger.info(f"Found {len(sessions)} sessions at {location}")
        return sessions
    except Exception as e:
        logger.error(f"Error querying sessions by location {location}: {e}")
        raise


@mcp.tool()
async def query_surf_sessions_by_date_range(
    start_date: str,
    end_date: str
) -> List[Dict[str, Any]]:
    """
    Find surf sessions within a date range.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format

    Returns:
        List of surf sessions within the date range
    """
    logger.info(f"Querying sessions by date range: {start_date} to {end_date}")

    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            SELECT * FROM sessions 
            WHERE date >= ? AND date <= ?
            ORDER BY date
        ''', (start_date, end_date))
        rows = c.fetchall()
        conn.close()

        columns = ['session_id', 'date', 'location', 'wave_height', 'wave_period',
                   'wind_speed', 'wind_direction', 'board_length', 'board_type',
                   'num_rights', 'num_lefts', 'num_wipeouts', 'session_length', 'notes']
        sessions = [dict(zip(columns, row)) for row in rows]

        logger.info(
            f"Found {len(sessions)} sessions in date range {start_date} to {end_date}")
        return sessions

    except Exception as e:
        logger.error(f"Error querying sessions by date range: {e}")
        raise


@mcp.tool()
async def analyze_surf_progress() -> Dict[str, Any]:
    """
    Analyze surf progression over time with key metrics and insights.

    Returns:
        Dictionary containing progress analysis and statistics
    """
    logger.info("Analyzing surf progress and generating statistics")

    try:
        sessions = list_sessions()

        if not sessions:
            logger.warning("No surf sessions found for analysis")
            return {'message': 'No surf sessions found', 'total_sessions': 0}

        # Sort sessions by date
        sessions.sort(key=lambda x: x['date'])

        total_sessions = len(sessions)
        total_waves = sum(s['num_rights'] + s['num_lefts'] for s in sessions)
        total_wipeouts = sum(s['num_wipeouts'] for s in sessions)
        total_time = sum(s['session_length'] for s in sessions)

        logger.info(
            f"Analyzing {total_sessions} sessions, {total_waves} total waves caught")

        # Calculate averages
        avg_waves_per_session = total_waves / total_sessions if total_sessions > 0 else 0
        avg_wipeouts_per_session = total_wipeouts / \
            total_sessions if total_sessions > 0 else 0
        wipeout_ratio = total_wipeouts / total_waves if total_waves > 0 else 0

        # Location frequency
        locations = {}
        for session in sessions:
            loc = session['location']
            locations[loc] = locations.get(loc, 0) + 1

        # Board type usage
        board_types = {}
        for session in sessions:
            board = session['board_type']
            board_types[board] = board_types.get(board, 0) + 1

        # Recent performance (last 30 days)
        cutoff_date = (datetime.now() - timedelta(days=30)
                       ).strftime('%Y-%m-%d')
        recent_sessions = [s for s in sessions if s['date'] >= cutoff_date]

        recent_stats = {}
        if recent_sessions:
            recent_waves = sum(s['num_rights'] + s['num_lefts']
                               for s in recent_sessions)
            recent_wipeouts = sum(s['num_wipeouts'] for s in recent_sessions)
            recent_stats = {
                'sessions_last_30_days': len(recent_sessions),
                'waves_last_30_days': recent_waves,
                'avg_waves_recent': recent_waves / len(recent_sessions),
                'wipeout_ratio_recent': recent_wipeouts / recent_waves if recent_waves > 0 else 0
            }

        result = {
            'total_sessions': total_sessions,
            'total_waves_caught': total_waves,
            'total_wipeouts': total_wipeouts,
            'total_time_surfing_minutes': total_time,
            'average_waves_per_session': round(avg_waves_per_session, 2),
            'average_wipeouts_per_session': round(avg_wipeouts_per_session, 2),
            'overall_wipeout_ratio': round(wipeout_ratio, 3),
            'favorite_locations': dict(sorted(locations.items(), key=lambda x: x[1], reverse=True)),
            'board_type_usage': board_types,
            'recent_performance': recent_stats,
            'date_range': {
                'first_session': sessions[0]['date'],
                'last_session': sessions[-1]['date']
            }
        }

        logger.info(
            f"Progress analysis complete: avg {avg_waves_per_session:.1f} waves/session, {wipeout_ratio:.3f} wipeout ratio")
        return result

    except Exception as e:
        logger.error(f"Error analyzing surf progress: {e}")
        raise


@mcp.tool()
async def get_performance_by_conditions() -> Dict[str, Any]:
    """
    Analyze surfing performance under different wave and wind conditions.

    Returns:
        Dictionary with performance metrics grouped by conditions
    """
    sessions = list_sessions()

    if not sessions:
        return {'message': 'No surf sessions found'}

    # Group by wave height ranges
    wave_height_groups = {
        'small (0-3ft)': [],
        'medium (3-6ft)': [],
        'large (6-10ft)': [],
        'big (10ft+)': []
    }

    for session in sessions:
        height = session['wave_height']
        waves_caught = session['num_rights'] + session['num_lefts']
        wipeouts = session['num_wipeouts']

        session_data = {
            'waves_caught': waves_caught,
            'wipeouts': wipeouts,
            'success_rate': waves_caught / (waves_caught + wipeouts) if (waves_caught + wipeouts) > 0 else 0
        }

        if height <= 3:
            wave_height_groups['small (0-3ft)'].append(session_data)
        elif height <= 6:
            wave_height_groups['medium (3-6ft)'].append(session_data)
        elif height <= 10:
            wave_height_groups['large (6-10ft)'].append(session_data)
        else:
            wave_height_groups['big (10ft+)'].append(session_data)

    # Calculate averages for each group
    performance_by_size = {}
    for size, group_sessions in wave_height_groups.items():
        if group_sessions:
            avg_waves = sum(s['waves_caught']
                            for s in group_sessions) / len(group_sessions)
            avg_wipeouts = sum(s['wipeouts']
                               for s in group_sessions) / len(group_sessions)
            avg_success = sum(s['success_rate']
                              for s in group_sessions) / len(group_sessions)

            performance_by_size[size] = {
                'session_count': len(group_sessions),
                'avg_waves_caught': round(avg_waves, 2),
                'avg_wipeouts': round(avg_wipeouts, 2),
                'avg_success_rate': round(avg_success, 3)
            }

    return {
        'performance_by_wave_size': performance_by_size,
        'total_sessions_analyzed': len(sessions)
    }


@mcp.tool()
async def get_equipment_performance() -> Dict[str, Any]:
    """
    Analyze performance with different surfboard setups.

    Returns:
        Dictionary with performance metrics by board type and length
    """
    sessions = list_sessions()

    if not sessions:
        return {'message': 'No surf sessions found'}

    # Group by board type
    board_performance = {}

    for session in sessions:
        board_type = session['board_type']
        board_length = session['board_length']
        waves_caught = session['num_rights'] + session['num_lefts']
        wipeouts = session['num_wipeouts']

        if board_type not in board_performance:
            board_performance[board_type] = {
                'sessions': 0,
                'total_waves': 0,
                'total_wipeouts': 0,
                'board_lengths': []
            }

        board_performance[board_type]['sessions'] += 1
        board_performance[board_type]['total_waves'] += waves_caught
        board_performance[board_type]['total_wipeouts'] += wipeouts
        board_performance[board_type]['board_lengths'].append(board_length)

    # Calculate performance metrics
    for board_type, data in board_performance.items():
        sessions_count = data['sessions']
        avg_waves = data['total_waves'] / sessions_count
        avg_wipeouts = data['total_wipeouts'] / sessions_count
        success_rate = data['total_waves'] / (data['total_waves'] + data['total_wipeouts']) if (
            data['total_waves'] + data['total_wipeouts']) > 0 else 0
        avg_length = sum(data['board_lengths']) / len(data['board_lengths'])

        board_performance[board_type] = {
            'sessions_count': sessions_count,
            'avg_waves_per_session': round(avg_waves, 2),
            'avg_wipeouts_per_session': round(avg_wipeouts, 2),
            'success_rate': round(success_rate, 3),
            'avg_board_length': round(avg_length, 1)
        }

    return {
        'equipment_performance': board_performance,
        'total_sessions_analyzed': len(sessions)
    }


if __name__ == "__main__":
    # Run the MCP server using stdio
    logger.info("Starting Surf Progress Assistant MCP Server...")
    logger.info(f"Database path: {DB_PATH}")

    try:
        # Check database connectivity
        sessions_count = len(list_sessions())
        logger.info(
            f"Database connected successfully. Found {sessions_count} existing sessions")

        logger.info("MCP Server ready for connections on stdio")
        mcp.run()

    except Exception as e:
        logger.error(f"Failed to start MCP server: {e}")
        sys.exit(1)
