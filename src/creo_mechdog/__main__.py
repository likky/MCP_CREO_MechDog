"""Start the installed MCP server with python -m creo_mechdog or creo-mechdog."""

from creo_mechdog.server import main as _server_main


def main() -> None:
    """Console-script entry point; reports this module as the runtime entry."""
    _server_main(entry_file=__file__)


if __name__ == "__main__":
    main()
