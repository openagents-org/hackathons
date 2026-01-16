#!/bin/bash
# Start InfraGenius Agent

echo "🤖 Starting InfraGenius Agent..."

# Check for .env file
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    exit 1
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

# Start the agent
echo "🚀 Connecting to network..."
openagents agent start ./agents/deployer.yaml

echo "✅ Agent stopped"
