# Figma to Next.js MCP

This project captures a selected Figma frame and makes its node data and screenshot available through a local MCP server. Connect an MCP-capable coding agent in VS Code to use the design context while editing the Next.js app. An optional Python pipeline can also generate and visually refine the page using Groq.

## Architecture

```mermaid
flowchart TD
    User["Select a Figma node"]
    UI["Figma plugin UI<br/>ui.html"]
    Plugin["Figma plugin logic<br/>code.js"]
    Bridge["Express bridge<br/>server.ts"]
    Assets[("MCP/resources/<br/>payload.json and image.png")]
    MCP["FastMCP server<br/>MCP/mcp-server.py"]
    Agent["VS Code MCP-capable agent"]
    Pipeline["Optional Python pipeline<br/>MCP/run.py"]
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
    MCP -->|"Tools and resources"| Agent
    Agent -->|"Edits page"| Page
    Pipeline -->|"Optional automated workflow"| Generate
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
- `MCP/mcp-server.py` exposes the design context through FastMCP at `http://localhost:8000/mcp`, including the `get_figma_context` and `get_figma_screenshot` tools and payload/image resources.
- `.vscode/mcp.json` configures the `figma-local` MCP server for VS Code. Connect an MCP-capable agent to this running server to inspect the Figma context and edit the Next.js app; this workflow does not require Groq.
- `MCP/run.py` coordinates the optional Groq-based generation, screenshot capture, and visual-correction pipeline.
- `MCP/tools/` contains the generation (`generate_code.py`), screenshot (`screenshot.py`), and correction (`correct_code.py`) steps.
- `generated-app/` is the Next.js app. The generated page written and refined by the pipeline is `generated-app/app/page.tsx`.

The optional generation and correction scripts read the saved resource files directly. The MCP context call in `run.py` retrieves context, but its result is not passed into those scripts.

## Requirements

- Node.js and npm
- Python and pip
- Python and pip, to run the local MCP server
- Python package `fastmcp`

For the optional Groq pipeline, also install `python-dotenv`, `groq`, and `playwright`, install Playwright's Chromium browser, and provide a Groq API key. There is currently no Python dependency manifest.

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

3. Install FastMCP in the Python environment you will use:

   ```sh
   python -m pip install fastmcp
   ```

4. In Figma, import the project as a development plugin using `manifest.json`.

5. To use the optional Groq pipeline, install its dependencies and configure the API key:

   ```sh
   python -m pip install python-dotenv groq playwright
   python -m playwright install chromium
   ```

   Add this to a `.env` file in the repository root:

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   ```

## Running the project

Start the services in separate terminals:

1. Start the Express bridge from the repository root:

   ```sh
   npm run dev
   ```

2. Start the MCP server from the repository root. VS Code's `.vscode/mcp.json` already points to this local server:

   ```sh
   python MCP/mcp-server.py
   ```

3. Start the Next.js app:

   ```sh
   cd generated-app
   npm run dev
   ```

4. In Figma, select a frame/node and use the plugin's **Get Selection** action to save the design data and image.

5. Choose how to use the design:

   - **VS Code agent:** Use an MCP-capable agent configured in VS Code and connect it to `figma-local`. The config is in `.vscode/mcp.json` and targets `http://localhost:8000/mcp`. After selecting a Figma node, ask the agent to use the MCP tools/resources (`get_figma_context`, `get_figma_screenshot`, `resource://payload`, and `resource://image`) and edit `generated-app/app/page.tsx`. This path does not need a Groq key or the Python generation scripts.
   - **Automated Groq pipeline:** Start the Next.js app, then run:

     ```sh
     python MCP/run.py
     ```

   The Groq pipeline expects the Next.js app to be running before it captures screenshots. You can also run the tools individually from the repository root:

```sh
python MCP/tools/generate_code.py
python MCP/tools/screenshot.py
python MCP/tools/correct_code.py
```

## Port note

The current defaults overlap: `server.ts` listens on port `3000`, while Next.js and `MCP/tools/screenshot.py` also use `http://localhost:3000`. These processes cannot all use that port at once. Configure the bridge and Next.js/screenshot URL to use distinct, matching ports before running either workflow that needs both services.
