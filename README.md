# Surf Progress Assistant

A comprehensive surf session tracking and analysis system with Model Context Protocol (MCP) integration. This project helps surfers log their sessions and analyze their progression and performance over time.

## Features

### Surf Session Tracking
- Log detailed surf sessions with wave conditions, equipment, and performance metrics
- Track waves caught (rights/lefts), wipeouts, and session duration
- Store notes and observations for each session
- SQLite database for local data storage

### Progress Analysis
- Comprehensive performance analytics across all sessions
- Performance analysis by wave conditions (size, period, wind)
- Equipment performance comparison (different boards/lengths)
- Location-based session analysis
- Progression tracking over time

### MCP Integration
- Full Model Context Protocol server for LLM integration
- Rich set of tools for querying and analyzing surf data
- Real-time insights and recommendations via AI chat

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd surf-progress-assistant
```

2. Install dependencies (using uv):
```bash
uv sync
```

3. Activate the virtual environment:
```bash
source .venv/bin/activate
```

## Usage

### Adding Surf Sessions

Use the MCP server tools or directly import the Python modules:

```python
from surf_sessions import add_session

session_data = {
    'session_id': 'unique-id',
    'date': '2024-09-19',
    'location': 'Malibu',
    'wave_height': 4.0,
    'wave_period': 12.0,
    'wind_speed': 8.0,
    'wind_direction': 'SW',
    'board_length': 6.2,
    'board_type': 'shortboard',
    'num_rights': 10,
    'num_lefts': 6,
    'num_wipeouts': 3,
    'session_length': 120,
    'notes': 'Great session with clean waves'
}

add_session(session_data)
```

### Running the MCP Server

Start the surf progress MCP server:

```bash
python surf_mcp_server.py
```

Or use the convenient startup script:

```bash
./start_mcp_server.sh
```

The server includes comprehensive logging to help with debugging and monitoring:
- Logs are written to both stderr and `surf_mcp_server.log`
- All tool calls and database operations are logged with timestamps
- Startup and connection status information is provided

### Testing with Sample Data

Run the test script to populate the database with sample data and test all MCP tools:

```bash
python test_mcp.py
```

## MCP Server Configuration

To connect this MCP server to LLM clients (like Claude Desktop), use the provided configuration:

```json
{
  "mcpServers": {
    "surf-progress-assistant": {
      "command": "python",
      "args": ["/path/to/surf-progress-assistant/surf_mcp_server.py"],
      "env": {
        "PYTHONPATH": "/path/to/surf-progress-assistant"
      }
    }
  }
}
```

Update the paths in `mcp_config.json` to match your installation directory.

## Available MCP Tools

The MCP server provides the following tools for LLM interaction:

1. **add_surf_session** - Add new surf sessions
2. **get_all_surf_sessions** - Retrieve all sessions
3. **get_surf_session_by_id** - Get specific session by ID
4. **query_surf_sessions_by_location** - Find sessions by location
5. **query_surf_sessions_by_date_range** - Find sessions in date range
6. **analyze_surf_progress** - Comprehensive progress analysis
7. **get_performance_by_conditions** - Performance by wave conditions
8. **get_equipment_performance** - Equipment performance analysis

## Database Schema

The surf sessions are stored in a SQLite database with the following structure:

- `session_id` - Unique identifier
- `date` - Session date
- `location` - Surf spot
- `wave_height` - Wave height in feet
- `wave_period` - Wave period in seconds
- `wind_speed` - Wind speed in mph
- `wind_direction` - Wind direction
- `board_length` - Board length in feet
- `board_type` - Type of surfboard
- `num_rights` - Right-hand waves caught
- `num_lefts` - Left-hand waves caught
- `num_wipeouts` - Number of wipeouts
- `session_length` - Duration in minutes
- `notes` - Session notes

## Development

Built using the [Model Context Protocol](https://modelcontextprotocol.io/) to enable seamless LLM integration for surf progress tracking and analysis.

### Project Structure

```
surf-progress-assistant/
├── surf_sessions.py      # Database operations
├── surf_mcp_server.py    # MCP server implementation
├── add_session.py        # CLI tool for manual session entry
├── test_mcp.py          # Testing and sample data
├── start_mcp_server.sh  # Server launcher script
├── mcp_config.json      # MCP server configuration
└── pyproject.toml       # Project configuration
```