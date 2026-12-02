from fastmcp import FastMCP
import json
from pathlib import Path
from fastmcp.utilities.types import Image


mcp = FastMCP("Figma_Local_Side")

BASE_DIR = Path(__file__).parent
RESOURCES_DIR = BASE_DIR / "resources"
PAYLOAD_PATH = RESOURCES_DIR / "payload.json"
IMAGE_PATH = RESOURCES_DIR / "image.png"


@mcp.resource("resource://payload")
def get_payload() -> str:
    """Returns the selected Figma node tree."""
    with PAYLOAD_PATH.open("r", encoding="utf-8") as payload_file:
        payload = json.load(payload_file)
    return json.dumps(payload, indent=2)

@mcp.resource("resource://image")
def get_image() -> bytes:
    """Returns the PNG render of the selected Figma frame."""
    return IMAGE_PATH.read_bytes()
   
@mcp.tool()
def get_figma_context() -> str:
    """Returns the current Figma design data as JSON for the coding agent."""
    return get_payload()

@mcp.tool()
def get_figma_screenshot() -> Image:
    """Returns the screenshot of the currently selected Figma design."""
    return Image(path=IMAGE_PATH)

if __name__ == "__main__":
    mcp.run(transport="http", port=8000)