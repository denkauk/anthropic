"""
MCP Server Configuration & Session Management
Demonstrates environment variable handling and multi-client session management
"""

from dotenv import load_dotenv
import os
import json
import asyncio
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

# CRITICAL: Load environment variables from .env file
load_dotenv()


@dataclass
class SessionContext:
    """Represents an individual client session"""
    session_id: str
    client_info: Dict[str, Any]
    connected_at: datetime
    state: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        print(f"[Session {self.session_id}] Initialized at {self.connected_at}")


class MCPServerConfig:
    """
    Manages MCP server configuration with environment variable resolution
    Simulates the configuration loading process
    """

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or self.find_config_file()
        self.config = self.load_config()
        self.validate_environment()

    @staticmethod
    def find_config_file() -> Optional[str]:
        """
        Simulate MCP config file resolution:
        1. Check project directory for .mcp.json
        2. Fall back to user home directory for .claude.json
        """
        project_config = os.path.join(os.getcwd(), ".mcp.json")
        user_config = os.path.expanduser("~/.claude.json")

        if os.path.exists(project_config):
            print(f"[Config] Using project-level config: {project_config}")
            return project_config
        elif os.path.exists(user_config):
            print(f"[Config] Using user-level config: {user_config}")
            return user_config
        else:
            print("[Config] No config file found, using defaults")
            return None

    def load_config(self) -> Dict[str, Any]:
        """Load and merge configuration with environment variable resolution"""

        # Default configuration structure
        default_config = {
            "server_name": "example_mcp_server",
            "version": "1.0.0",
            "environment": {},
            "resources": {}
        }

        if self.config_path and os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    file_config = json.load(f)
                    # Merge with defaults
                    default_config.update(file_config)
            except Exception as e:
                print(f"[Config] Error loading {self.config_path}: {e}")

        # Resolve environment variable references
        return self.resolve_env_vars(default_config)

    def resolve_env_vars(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolve ${VAR_NAME} references in configuration
        Simulates MCP's environment variable expansion
        """

        def resolve_value(value):
            if isinstance(value, str):
                # Handle ${VAR_NAME} syntax
                if value.startswith("${") and value.endswith("}"):
                    var_name = value[2:-1]
                    env_value = os.getenv(var_name)
                    if env_value is None:
                        print(f"[Config] WARNING: Environment variable {var_name} not found")
                        return value  # Keep placeholder if not found
                    return env_value
                return value
            elif isinstance(value, dict):
                return {k: resolve_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [resolve_value(item) for item in value]
            return value

        return resolve_value(config)

    def validate_environment(self):
        """Validate required environment variables are present"""
        required_vars = self.config.get("required_env_vars", [])
        missing_vars = [var for var in required_vars if not os.getenv(var)]

        if missing_vars:
            print(f"[Config] ERROR: Missing required environment variables: {missing_vars}")
            raise EnvironmentError(f"Required environment variables not set: {missing_vars}")

        print(f"[Config] All required environment variables validated")

    def get_resource_config(self, resource_name: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific resource"""
        return self.config.get("resources", {}).get(resource_name)


class MCPServer:
    """
    Production-grade MCP server with session management
    Demonstrates proper lifecycle and environment handling
    """

    def __init__(self, config: MCPServerConfig):
        self.config = config
        self.sessions: Dict[str, SessionContext] = {}
        self.resource_pool = self.initialize_resources()
        print(f"[Server] {config.config['server_name']} initialized")

    def initialize_resources(self) -> Dict[str, Any]:
        """
        Initialize shared resources using configuration
        In production: database connection pools, API clients, etc.
        """
        resources = {}

        # Example: Database connection using environment variables
        db_config = self.config.get_resource_config("database")
        if db_config:
            # Simulate database connection
            db_host = db_config.get("host", "localhost")
            db_port = db_config.get("port", 5432)
            db_name = db_config.get("name")

            print(f"[Resources] Initializing database connection: {db_host}:{db_port}/{db_name}")

            # In production: actual connection pool
            resources["database"] = {
                "type": "postgresql",
                "host": db_host,
                "port": db_port,
                "database": db_name,
                "status": "connected"
            }

        # Example: API client using API key from environment
        api_key = os.getenv("EXTERNAL_API_KEY")
        if api_key:
            print(f"[Resources] Initializing external API client (key: {api_key[:8]}...)")
            resources["external_api"] = {
                "type": "http_client",
                "base_url": os.getenv("EXTERNAL_API_URL", "https://api.example.com"),
                "authenticated": True
            }

        return resources

    def create_session(self, client_info: Dict[str, Any]) -> str:
        """Create new client session"""
        session_id = f"sess-{len(self.sessions) + 1:04d}"
        session = SessionContext(
            session_id=session_id,
            client_info=client_info,
            connected_at=datetime.now()
        )
        self.sessions[session_id] = session
        print(f"[Server] Session {session_id} created for client: {client_info.get('name', 'unknown')}")
        return session_id

    def get_session(self, session_id: str) -> Optional[SessionContext]:
        """Retrieve session context"""
        return self.sessions.get(session_id)

    def close_session(self, session_id: str):
        """Clean up session resources"""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            duration = (datetime.now() - session.connected_at).total_seconds()
            print(f"[Session {session_id}] Closed after {duration:.2f} seconds")
            del self.sessions[session_id]

    def handle_tool_call(self, session_id: str, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle tool execution within session context
        Demonstrates resource access from pool
        """
        session = self.get_session(session_id)
        if not session:
            return {
                "success": False,
                "error": f"Invalid session: {session_id}"
            }

        print(f"[Session {session_id}] Executing tool: {tool_name}")

        # Example: Database query tool
        if tool_name == "query_database":
            db_resource = self.resource_pool.get("database")
            if not db_resource:
                return {
                    "success": False,
                    "error": "Database resource not initialized"
                }

            query = tool_input.get("query", "")
            print(f"[Session {session_id}] Running query: {query}")

            # Simulate query execution
            return {
                "success": True,
                "rows": [
                    {"id": 1, "name": "Example Row 1"},
                    {"id": 2, "name": "Example Row 2"}
                ],
                "count": 2
            }

        # Example: External API call
        elif tool_name == "call_external_api":
            api_resource = self.resource_pool.get("external_api")
            if not api_resource:
                return {
                    "success": False,
                    "error": "External API resource not initialized (check EXTERNAL_API_KEY)"
                }

            endpoint = tool_input.get("endpoint", "")
            print(f"[Session {session_id}] API call: {api_resource['base_url']}{endpoint}")

            return {
                "success": True,
                "status_code": 200,
                "data": {"message": "API call successful"}
            }

        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}"
        }


def demonstrate_mcp_configuration():
    """
    Demonstrate MCP server configuration and session management
    """
    print("=" * 80)
    print("MCP SERVER CONFIGURATION & SESSION MANAGEMENT")
    print("=" * 80)
    print()

    # Display environment variables being used
    print("[Environment] Loading configuration from environment:")
    print(f"  ANTHROPIC_API_KEY: {'✓ Set' if os.getenv('ANTHROPIC_API_KEY') else '✗ Missing'}")
    print(f"  DATABASE_HOST: {os.getenv('DATABASE_HOST', 'Not set (using default)')}")
    print(f"  DATABASE_NAME: {os.getenv('DATABASE_NAME', 'Not set')}")
    print(f"  EXTERNAL_API_KEY: {'✓ Set' if os.getenv('EXTERNAL_API_KEY') else '✗ Missing'}")
    print(f"  EXTERNAL_API_URL: {os.getenv('EXTERNAL_API_URL', 'Not set (using default)')}")
    print()

    # Create example configuration programmatically
    # In production, this would be loaded from .mcp.json
    example_config = {
        "server_name": "production_mcp_server",
        "version": "2.1.0",
        "required_env_vars": ["ANTHROPIC_API_KEY"],
        "environment": {
            "api_key": "${ANTHROPIC_API_KEY}",
            "log_level": "${LOG_LEVEL}"
        },
        "resources": {
            "database": {
                "host": "${DATABASE_HOST}",
                "port": 5432,
                "name": "${DATABASE_NAME}"
            },
            "external_api": {
                "url": "${EXTERNAL_API_URL}"
            }
        }
    }

    # Save temporary config file for demonstration
    config_path = ".mcp.json"
    with open(config_path, 'w') as f:
        json.dump(example_config, f, indent=2)

    try:
        # Initialize MCP server with configuration
        config = MCPServerConfig(config_path)
        server = MCPServer(config)

        print()
        print("=" * 80)
        print("SIMULATING MULTI-CLIENT SESSIONS")
        print("=" * 80)
        print()

        # Simulate multiple client sessions
        session1 = server.create_session({"name": "Claude Desktop", "version": "1.0"})
        session2 = server.create_session({"name": "API Client", "version": "2.3"})

        # Execute tools in different sessions
        result1 = server.handle_tool_call(
            session1,
            "query_database",
            {"query": "SELECT * FROM users WHERE active = true"}
        )
        print(f"[Session {session1}] Result: {json.dumps(result1, indent=2)}")
        print()

        result2 = server.handle_tool_call(
            session2,
            "call_external_api",
            {"endpoint": "/v1/data", "method": "GET"}
        )
        print(f"[Session {session2}] Result: {json.dumps(result2, indent=2)}")
        print()

        # Clean up sessions
        server.close_session(session1)
        server.close_session(session2)

        print()
        print("=" * 80)
        print("CONFIGURATION SUMMARY")
        print("=" * 80)
        print(f"Server Name: {config.config['server_name']}")
        print(f"Version: {config.config['version']}")
        print(f"Active Sessions: {len(server.sessions)}")
        print(f"Resource Pool: {list(server.resource_pool.keys())}")

    finally:
        # Clean up temporary config file
        if os.path.exists(config_path):
            os.remove(config_path)


if __name__ == "__main__":
    demonstrate_mcp_configuration()