#!/bin/bash

# Surf Progress Assistant MCP Server Launcher
# This script starts the MCP server for surf session tracking

echo "🏄 Starting Surf Progress Assistant MCP Server..."
echo "================================================"

# Check if we're in the right directory
if [ ! -f "surf_mcp_server.py" ]; then
    echo "❌ Error: surf_mcp_server.py not found in current directory"
    echo "Please run this script from the surf-progress-assistant directory"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Error: Virtual environment not found (.venv directory missing)"
    echo "Please run 'uv sync' to create the virtual environment"
    exit 1
fi

# Activate virtual environment and start the server
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

echo "🚀 Starting MCP server..."
echo "📊 Database: $(ls -la surf_sessions.db 2>/dev/null | awk '{print $5}') bytes" || echo "📊 Database: Not yet created"
echo "� Logs will be written to: surf_mcp_server.log"
echo "�🔌 Ready for LLM connections..."
echo ""
echo "To connect from Claude Desktop, add this to your MCP config:"
echo "{"
echo "  \"mcpServers\": {"
echo "    \"surf-progress-assistant\": {"
echo "      \"command\": \"uv\","
echo "      \"args\": [\"run\", \"python\", \"surf_mcp_server.py\"],"
echo "      \"cwd\": \"$(pwd)\""
echo "    }"
echo "  }"
echo "}"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================================"

# Start the MCP server
python surf_mcp_server.py
