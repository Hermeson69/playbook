"""Ponto de entrada CLI do servidor MCP unificado."""

from playbook_mcp.server import create_server


def main() -> None:
    """Inicia o servidor MCP sobre ``stdio``."""
    server = create_server()
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
