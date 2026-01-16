"""
InfraGenius Memory Tools - Long-term memory for stateful DevOps

These tools give InfraGenius persistent memory across sessions.
Powered by MemU - the agent remembers deployments, configs, and learns from errors.
"""

import os
from typing import Optional

# Try to import the tool decorator
try:
    from openagents.workspace.tool_decorator import tool
except ImportError:
    def tool(func=None, *, name=None, description=None, input_schema=None):
        if func is not None:
            return func
        return lambda f: f

# Lazy-loaded MemU service
_memu_service = None
_memu_adapter = None


def _get_memu():
    """Lazily initialize MemU service and adapter."""
    global _memu_service, _memu_adapter
    
    if _memu_adapter is not None:
        return _memu_adapter
    
    try:
        from memu.app.service import MemoryService
        from memu.adapters.openagents import MemUOpenAgentsAdapter
        from memu.adapters.openagents.tools import set_memu_service
        
        # Support custom LLM providers (Nebius, Groq, etc.) via environment variables
        # Uses OpenAI-compatible API format with custom base_url
        # Priority: MEMU_API_KEY > NEBIUS_API_KEY > GROQ_API_KEY > OPENAI_API_KEY
        llm_api_key = (
            os.environ.get("MEMU_API_KEY") or 
            os.environ.get("NEBIUS_API_KEY") or 
            os.environ.get("GROQ_API_KEY") or 
            os.environ.get("OPENAI_API_KEY")
        )
        llm_base_url = os.environ.get("MEMU_BASE_URL", "https://api.tokenfactory.nebius.com/v1/")
        llm_chat_model = os.environ.get("MEMU_CHAT_MODEL", "Qwen/Qwen3-30B-A3B-Instruct-2507")
        
        # Embedding config - Nebius has embeddings, so use same provider by default
        embed_api_key = os.environ.get("MEMU_EMBED_API_KEY") or llm_api_key
        embed_base_url = os.environ.get("MEMU_EMBED_BASE_URL") or llm_base_url
        embed_model = os.environ.get("MEMU_EMBED_MODEL", "BAAI/bge-multilingual-gemma2")
        
        # Initialize MemU with environment-based config
        _memu_service = MemoryService(
            llm_profiles={
                "default": {
                    "provider": "openai",  # OpenAI-compatible API format
                    "base_url": llm_base_url,
                    "api_key": llm_api_key,
                    "chat_model": llm_chat_model,
                    "client_backend": "httpx",  # Use HTTP client for custom endpoints
                },
                "embedding": {
                    "provider": "openai",
                    "base_url": embed_base_url,
                    "api_key": embed_api_key,
                    "embed_model": embed_model,
                },
            },
            database_config={
                "metadata_store": {
                    "provider": "sqlite",
                    "path": os.environ.get("MEMU_DB_PATH", "infra_memory.db"),
                },
            },
        )
        
        _memu_adapter = MemUOpenAgentsAdapter(service=_memu_service)
        _memu_adapter.initialize(agent_id="infra-genius")
        set_memu_service(_memu_service)
        
        return _memu_adapter
        
    except ImportError as e:
        raise RuntimeError(f"MemU not installed. Run: pip install memu\nError: {e}")
    except Exception as e:
        raise RuntimeError(f"Failed to initialize MemU: {e}")


@tool(description="Store deployment info, configs, or learnings in long-term memory")
def remember(content: str, category: str = "deployment") -> str:
    """
    Store information in memory for future recall.
    
    Args:
        content: What to remember (deployment details, config, error, learning)
        category: Category tag - deployment, config, error, learning, service
    
    Returns:
        Confirmation message
    """
    try:
        from memu.adapters.openagents.tools import memorize
        
        _get_memu()  # Ensure initialized
        
        # Tag content with category for better retrieval
        tagged_content = f"[{category.upper()}] {content}"
        
        return memorize(content=tagged_content, modality="text")
        
    except Exception as e:
        return f"❌ Failed to remember: {e}"


@tool(description="Search memory for relevant past deployments, configs, or learnings")
def recall(query: str, top_k: int = 5) -> str:
    """
    Search memory for relevant information.
    
    Args:
        query: What to search for (e.g., "postgres deployment", "auth service config")
        top_k: Maximum results to return (default: 5)
    
    Returns:
        Relevant memories
    """
    try:
        from memu.adapters.openagents.tools import retrieve
        
        _get_memu()  # Ensure initialized
        
        return retrieve(query=query, top_k=top_k)
        
    except Exception as e:
        return f"❌ Failed to recall: {e}"


@tool(description="List recent memories stored by the agent")
def list_memories(limit: int = 10, category: Optional[str] = None) -> str:
    """
    List recent memories.
    
    Args:
        limit: Maximum items to show (default: 10)
        category: Optional filter by category (deployment, config, error, learning)
    
    Returns:
        List of stored memories
    """
    try:
        from memu.adapters.openagents.tools import list_memories as _list_memories
        
        _get_memu()  # Ensure initialized
        
        return _list_memories(limit=limit)
        
    except Exception as e:
        return f"❌ Failed to list memories: {e}"


@tool(description="Get details of a specific memory by ID")
def get_memory(memory_id: str) -> str:
    """
    Get a specific memory item by ID.
    
    Args:
        memory_id: The ID of the memory to retrieve
    
    Returns:
        Full memory details
    """
    try:
        from memu.adapters.openagents.tools import get_memory as _get_memory
        
        _get_memu()  # Ensure initialized
        
        return _get_memory(memory_id=memory_id)
        
    except Exception as e:
        return f"❌ Failed to get memory: {e}"


@tool(description="Remember a deployment with structured metadata")
def remember_deployment(
    repo: str,
    platform: str,
    service_name: str,
    url: str,
    status: str = "deployed",
    notes: str = ""
) -> str:
    """
    Store a deployment record with structured metadata.
    
    Args:
        repo: Repository URL or name
        platform: Platform (e2b, zeabur, etc.)
        service_name: Name of the deployed service
        url: Live URL of the deployment
        status: Status (deployed, failed, healthy, degraded)
        notes: Additional notes
    
    Returns:
        Confirmation message
    """
    try:
        from memu.adapters.openagents.tools import memorize
        
        _get_memu()  # Ensure initialized
        
        # Create structured deployment record
        content = f"""[DEPLOYMENT]
Repository: {repo}
Platform: {platform}
Service: {service_name}
URL: {url}
Status: {status}
Notes: {notes}
"""
        
        return memorize(content=content, modality="text")
        
    except Exception as e:
        return f"❌ Failed to remember deployment: {e}"


@tool(description="Find past deployments for a repository or service")
def find_deployments(query: str) -> str:
    """
    Search for past deployments matching a query.
    
    Args:
        query: Repository name, service name, or platform to search for
    
    Returns:
        Matching deployment records
    """
    try:
        from memu.adapters.openagents.tools import retrieve
        
        _get_memu()  # Ensure initialized
        
        # Search with deployment context
        search_query = f"deployment {query}"
        
        return retrieve(query=search_query, top_k=5)
        
    except Exception as e:
        return f"❌ Failed to find deployments: {e}"
