# Surf Progress Assistant - MCP Integration Guide

This guide explains how to integrate the Surf Progress Assistant MCP server with various LLM clients to enable AI-powered surf session analysis and tracking.

## Quick Start

1. **Install Dependencies**
   ```bash
   cd surf-progress-assistant
   uv sync
   ```

2. **Test the Setup**
   ```bash
   source .venv/bin/activate
   python test_mcp.py
   ```

3. **Start the MCP Server**
   ```bash
   ./start_mcp_server.sh
   ```

## MCP Server Capabilities

The Surf Progress Assistant MCP server provides these tools to LLMs:

### Session Management
- **`add_surf_session`** - Add new surf sessions with detailed metrics
- **`get_all_surf_sessions`** - Retrieve all sessions
- **`get_surf_session_by_id`** - Get specific session by ID
- **`query_surf_sessions_by_location`** - Find sessions by surf spot
- **`query_surf_sessions_by_date_range`** - Find sessions within date range

### Analytics & Insights
- **`analyze_surf_progress`** - Comprehensive progression analysis
- **`get_performance_by_conditions`** - Performance by wave size/conditions
- **`get_equipment_performance`** - Analyze board performance

## LLM Client Integration

### Claude Desktop (Anthropic)

1. **Install Claude Desktop** from [Claude.ai](https://claude.ai/download)

2. **Configure MCP Server** - Add to your Claude Desktop configuration file:

   **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

   ```json
   {
     "mcpServers": {
       "surf-progress-assistant": {
         "command": "uv",
         "args": ["run", "python", "surf_mcp_server.py"],
         "cwd": "/absolute/path/to/surf-progress-assistant"
       }
     }
   }
   ```

3. **Restart Claude Desktop** to load the MCP server

4. **Start Chatting** - You can now ask Claude to:
   - "Add my surf session from today at Malibu"
   - "Analyze my surfing progression over the last month"
   - "What's my performance like in bigger waves?"
   - "How do different boards affect my wave count?"

### Continue.dev (VS Code)

1. **Install Continue extension** in VS Code

2. **Configure MCP** in your `continue.config.json`:
   ```json
   {
     "models": [...],
     "mcpServers": [
       {
         "name": "surf-progress-assistant",
         "command": "uv",
         "args": ["run", "python", "surf_mcp_server.py"],
         "cwd": "/absolute/path/to/surf-progress-assistant"
       }
     ]
   }
   ```

### Open Interpreter

1. **Install Open Interpreter**:
   ```bash
   pip install open-interpreter
   ```

2. **Start with MCP**:
   ```bash
   interpreter --mcp surf-progress-assistant
   ```

### Custom Python Client

```python
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "surf_mcp_server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the client
            await session.initialize()
            
            # List available tools
            tools = await session.list_tools()
            print("Available tools:", [tool.name for tool in tools.tools])
            
            # Add a surf session
            result = await session.call_tool(
                "add_surf_session",
                {
                    "date": "2024-09-19",
                    "location": "Malibu",
                    "wave_height": 4.0,
                    "wave_period": 12.0,
                    "wind_speed": 8.0,
                    "wind_direction": "SW",
                    "board_length": 6.2,
                    "board_type": "shortboard",
                    "num_rights": 10,
                    "num_lefts": 6,
                    "num_wipeouts": 2,
                    "session_length": 120,
                    "notes": "Perfect conditions!"
                }
            )
            print("Session added:", result)

if __name__ == "__main__":
    asyncio.run(main())
```

## Example LLM Interactions

Once connected, you can ask your LLM natural language questions like:

### Session Logging
- "Log my surf session: 2 hours at Malibu, 4ft waves, caught 15 waves on my 6'2 shortboard"
- "Add today's session: Manhattan Beach, small 2ft waves, longboard, 8 waves, 1 wipeout"

### Progress Analysis
- "How has my surfing improved over the last 3 months?"
- "What's my average wave count per session?"
- "Show me my wipeout ratio trends"

### Performance Insights
- "How do I perform in different wave sizes?"
- "Which board gives me the best wave count?"
- "Where do I surf most often and how's my performance there?"

### Equipment Comparison
- "Compare my performance on shortboard vs longboard"
- "What board length works best for me?"
- "Should I try a different board type?"

### Condition Analysis
- "How do wind conditions affect my performance?"
- "What wave period gives me the best sessions?"
- "When do I have my best success rates?"

## Database Schema

The surf sessions are stored with these fields:

```python
{
    "session_id": "unique-uuid",
    "date": "YYYY-MM-DD",
    "location": "surf spot name",
    "wave_height": 4.0,  # feet
    "wave_period": 12.0,  # seconds
    "wind_speed": 8.0,   # mph
    "wind_direction": "SW",
    "board_length": 6.2, # feet
    "board_type": "shortboard",
    "num_rights": 10,    # right-hand waves
    "num_lefts": 6,      # left-hand waves
    "num_wipeouts": 2,
    "session_length": 120, # minutes
    "notes": "session notes"
}
```

## Manual Session Entry

For quick manual entry, use the CLI tool:

```bash
# Interactive mode
python add_session.py

# Command line mode
python add_session.py add \
  --location "Malibu" \
  --wave-height 4.0 \
  --wave-period 12 \
  --wind-speed 8 \
  --wind-direction SW \
  --board-length 6.2 \
  --board-type shortboard \
  --rights 10 \
  --lefts 6 \
  --wipeouts 2 \
  --session-length 120 \
  --notes "Perfect conditions!"

# List all sessions
python add_session.py list
```

## Troubleshooting

### MCP Server Won't Start
- Ensure virtual environment is activated: `source .venv/bin/activate`
- Check dependencies: `uv sync`
- Verify Python version: `python --version` (requires Python 3.12+)

### LLM Can't Connect
- Check absolute paths in MCP configuration
- Ensure MCP server is running: `python surf_mcp_server.py`
- Verify no port conflicts

### Database Issues
- Database is created automatically on first run
- Check permissions in the project directory
- For reset: delete `surf_sessions.db` and restart

### Performance Tips
- The database is SQLite-based and stores locally
- Regular backups recommended for valuable data
- Consider data export for long-term analysis

## Data Export & Backup

Export your data:
```python
from surf_sessions import list_sessions
import json

sessions = list_sessions()
with open('surf_sessions_backup.json', 'w') as f:
    json.dump(sessions, f, indent=2)
```

Import data:
```python
from surf_sessions import add_session
import json

with open('surf_sessions_backup.json', 'r') as f:
    sessions = json.load(f)
    
for session in sessions:
    add_session(session)
```

## Advanced Features

### Custom Analytics
The MCP server can be extended with additional analytics tools. Add new functions to `surf_mcp_server.py` and decorate with `@mcp.tool()`.

### Integration with Surf Forecasting
The project includes NDBC buoy data integration (`forecast.py`) for combining session logs with forecast accuracy analysis.

### Web Interface
Consider building a web dashboard using the same database for visual progress tracking.

## Support

For issues or feature requests:
1. Check the logs when running the MCP server
2. Test with `python test_mcp.py`
3. Verify database integrity with `python add_session.py list`
