# Figma to Next.js MCP

This project captures a selected Figma frame, saves its node data and PNG locally, then uses a Python pipeline and Groq to generate and visually refine a Next.js page.

## Architecture

```mermaid
flowchart TD
    User["Select a Figma node"]
    UI["Figma plugin UI<br/>ui.html"]
    Plugin["Figma plugin logic<br/>code.js"]
    Bridge["Express bridge<br/>server.ts"]
    Assets[("MCP/resources/<br/>payload.json and image.png")]
    MCP["FastMCP server<br/>MCP/mcp-server.py"]
    Pipeline["Pipeline runner<br/>MCP/run.py"]
    Generate["Generate page<br/>tools/generate_code.py"]
    Capture["Capture rendered page<br/>tools/screenshot.py"]
    Correct["Visually refine page<br/>tools/correct_code.py"]
    Groq["Groq model"]
    Page["generated-app/app/page.tsx"]
    App["Next.js app"]
    Screenshot[("MCP/resources/generated.png")]

    User --> UI --> Plugin
    Plugin -->|"PNG + serialized node data"| Bridge
    Bridge --> Assets
    Assets --> MCP
    Pipeline -->|"Fetches design context"| MCP
    Pipeline --> Generate
    Assets --> Generate
    Generate <-->|"Design input and generated TSX"| Groq
    Generate --> Page
    Page --> App
    App --> Capture
    Capture --> Screenshot
    Assets --> Correct
    Screenshot --> Correct
    Correct <-->|"Target/current images and revised TSX"| Groq
    Correct --> Page
```

## Project areas

- `code.js` and `ui.html` run in the Figma plugin. The plugin serializes the selected node and exports its PNG.
- `server.ts` is the local Express bridge. It receives the image and chunked payload and saves them under `MCP/resources/`.
- `MCP/mcp-server.py` exposes the design context through FastMCP at `http://localhost:8000/mcp`.
- `MCP/run.py` coordinates MCP context retrieval, initial code generation, screenshot capture, and visual correction.
- `MCP/tools/` contains the generation (`generate_code.py`), screenshot (`screenshot.py`), and correction (`correct_code.py`) steps.
- `generated-app/` is the Next.js app. The generated page written and refined by the pipeline is `generated-app/app/page.tsx`.

The generation and correction scripts read the saved resource files directly. The MCP context call in `run.py` retrieves context, but its result is not passed into those scripts.

## Requirements

- Node.js and npm
- Python and pip
- A Groq API key
- Python packages used by the project: `fastmcp`, `prefab_ui`, `python-dotenv`, `groq`, Pillow, and Playwright
- Playwright's Chromium browser (`playwright install chromium`)

There is currently no Python dependency manifest, so install the Python packages in the environment you use to run the scripts.

## Setup

1. Install the root Node dependencies:

   ```sh
   npm install
   ```

2. Install the Next.js app dependencies:

   ```sh
   cd generated-app
   npm install
   ```

3. Create a `.env` file in the repository root and add your Groq key:

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   ```

4. Install the Python dependencies in your chosen Python environment and install Playwright's browser:

   ```sh
   python -m pip install fastmcp prefab-ui python-dotenv groq pillow playwright
   python -m playwright install chromium
   ```

5. In Figma, import the project as a development plugin using `manifest.json`.

## Running the project

Start the services in separate terminals:

1. Start the Express bridge from the repository root:

   ```sh
   npm run dev
   ```

2. Start the MCP server from the repository root:

   ```sh
   python MCP/mcp-server.py
   ```

3. Start the Next.js app:

   ```sh
   cd generated-app
   npm run dev
   ```

4. In Figma, select a frame/node and use the plugin's **Get Selection** action to save the design data and image.

5. Run the generation and visual-refinement pipeline from the repository root:

   ```sh
   python MCP/run.py
   ```

The pipeline expects the Next.js app to be running before it captures screenshots. You can also run the tools individually from the repository root:

```sh
python MCP/tools/generate_code.py
python MCP/tools/screenshot.py
python MCP/tools/correct_code.py
```

## Port note

The current defaults overlap: `server.ts` listens on port `3000`, while Next.js and `MCP/tools/screenshot.py` also use `http://localhost:3000`. These processes cannot all use that port at once. Configure the bridge and Next.js/screenshot URL to use distinct, matching ports before running the full workflow.
