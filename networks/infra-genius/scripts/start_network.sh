#!/bin/bash
# Start InfraGenius Network

echo "🚀 Starting InfraGenius Network..."

# Check for .env file
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "   Copy .env.example to .env and add your API keys"
    exit 1
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

# Check required keys
if [ -z "$E2B_API_KEY" ]; then
    echo "❌ Error: E2B_API_KEY not set"
    exit 1
fi

if [ -z "$GROQ_API_KEY" ] && [ -z "$CUSTOM_API_KEY" ]; then
    echo "❌ Error: GROQ_API_KEY or CUSTOM_API_KEY not set"
    exit 1
fi

echo "✅ Environment loaded"

# Start the network
echo "📡 Starting OpenAgents network on port 8700..."
openagents network start . &
NETWORK_PID=$!

# Wait for network to be ready
sleep 3

# Check if network started
if ! kill -0 $NETWORK_PID 2>/dev/null; then
    echo "❌ Network failed to start"
    exit 1
fi

echo "✅ Network started (PID: $NETWORK_PID)"
echo ""
echo "🌐 Studio UI: http://localhost:8700/studio"
echo ""
echo "To start the agent, run in another terminal:"
echo "  ./scripts/start_agent.sh"
echo ""
echo "Press Ctrl+C to stop the network"

# Wait for network process
wait $NETWORK_PID
