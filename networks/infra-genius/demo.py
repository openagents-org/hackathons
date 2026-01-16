#!/usr/bin/env python3
"""
InfraGenius Demo Script

Demonstrates memory-aware infrastructure automation:
1. Store a deployment in memory
2. Recall past deployments
3. Show learning from errors

Run this after starting the network and agent.
"""

import os
import sys
from pathlib import Path

# Load environment
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        if line.strip() and not line.startswith("#") and "=" in line:
            key, val = line.split("=", 1)
            os.environ[key.strip()] = val.strip()

# Add memU to path
memu_path = Path(__file__).parent.parent.parent / "memU" / "src"
if memu_path.exists():
    sys.path.insert(0, str(memu_path))


def demo_memory_tools():
    """Demonstrate MemU memory tools working with InfraGenius."""
    print("=" * 60)
    print("🚀 InfraGenius Memory Demo")
    print("=" * 60)
    print()
    
    # Import memory tools
    from tools.memory import remember, recall, list_memories, remember_deployment, find_deployments
    
    # Demo 1: Store a deployment
    print("1️⃣ Storing deployment in memory...")
    result = remember_deployment(
        repo="github.com/demo/api",
        platform="e2b",
        service_name="api-demo",
        url="https://8000-demo.e2b.app",
        status="deployed",
        notes="Demo deployment for hackathon"
    )
    print(f"   {result}")
    print()
    
    # Demo 2: Store a learning
    print("2️⃣ Storing a learning...")
    result = remember(
        content="NODE_ENV must be set to 'production' for Node.js apps to work correctly",
        category="learning"
    )
    print(f"   {result}")
    print()
    
    # Demo 3: Recall deployments
    print("3️⃣ Recalling past deployments...")
    result = find_deployments("api")
    print(f"   {result}")
    print()
    
    # Demo 4: List all memories
    print("4️⃣ Listing all memories...")
    result = list_memories(limit=5)
    print(f"   {result}")
    print()
    
    # Demo 5: Semantic search
    print("5️⃣ Searching for Node.js tips...")
    result = recall("how to deploy node apps", top_k=3)
    print(f"   {result}")
    print()
    
    print("=" * 60)
    print("✅ Demo complete! Memory is working.")
    print("=" * 60)


if __name__ == "__main__":
    demo_memory_tools()
