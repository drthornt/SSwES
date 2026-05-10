# SSwES - EVE Online Static Data MCP Server

**Spread Sheet with Extra Steps** - A Model Context Protocol (MCP) server for EVE Online's Static Data Export (SDE)

## Overview

SSwES provides programmatic access to EVE Online's comprehensive static data through a standardized MCP interface. This allows AI assistants, tools, and applications to query EVE Online game data including ships, items, locations, and more.

## Features

- **MCP Protocol Support**: Full JSON-RPC 2.0 implementation with STDIO and SSE transports
- **Ship Data Access**: Query ships by ID, name, hull class, and technical specifications
- **Comprehensive SDE Coverage**: Access to all EVE Online static data including items, locations, dogma attributes, and market information
- **Filtering & Classification**: Support for faction, Tech II, Tech III, and special edition ships
- **Documentation**: Complete data inventory and UML diagrams of data relationships

## Architecture

### Core Components

- **`mcp_server.py`**: Main MCP server implementation with JSON-RPC handlers
- **`eve-online-static-data-jsonl/`**: EVE Online Static Data Export in JSON Lines format
- **`DATA.md`**: Comprehensive inventory of available data sets with UML diagrams
- **`diagrams/`**: Mermaid source files for data relationship visualization
- **`scripts/static-data-reader.py`**: Utility for exploring the SDE data

### Data Structure

The SDE is organized as JSON Lines files, where each line contains one JSON object:

- **Categories**: Top-level item groupings (Ships, Modules, etc.)
- **Groups**: Sub-categories within categories
- **Types**: Individual items with full specifications
- **Dogma**: Game mechanics and attributes
- **Map Data**: Solar systems, constellations, regions
- **NPC Data**: Corporations, stations, agents

## Installation

### Prerequisites

- Python 3.8+
- EVE Online Static Data Export (JSON format)

### Setup Steps

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd SSwES
   ```

2. **Download EVE Online SDE**:
   - Visit https://developers.eveonline.com/static-data
   - Download the JSON version of the Static Data Export
   - Extract to a folder named `eve-online-static-data-jsonl` in the project root

3. **Install dependencies** (if any):
   ```bash
   # No external dependencies required for basic functionality
   # Optional: Install mermaid-cli for diagram generation
   npm install -g @mermaid-js/mermaid-cli
   ```

## Usage

### Starting the Server

Run with STDIO transport (for direct integration):
```bash
python mcp_server.py --stdio
```

Run with SSE transport (for web clients):
```bash
python mcp_server.py --sse --host 127.0.0.1 --port 8765
```

Run both transports simultaneously:
```bash
python mcp_server.py --stdio --sse
```

### MCP Methods

#### Core Methods

- **`initialize`**: Get server capabilities
- **`ping`**: Health check
- **`echo`**: Echo parameters back

#### Ship Query Methods

- **`getShipByID`**: Get ship details by type ID
  ```json
  {"jsonrpc":"2.0","id":1,"method":"getShipByID","params":{"id":29986}}
  ```

- **`getShipByName`**: Search ships by name with optional filters
  ```json
  {"jsonrpc":"2.0","id":2,"method":"getShipByName","params":{"name":"Raven","includeFaction":true,"includeT2":true}}
  ```

- **`getShipsByHull`**: Get ships by hull class (frigate, cruiser, battleship, etc.)
  ```json
  {"jsonrpc":"2.0","id":3,"method":"getShipsByHull","params":{"hull":"frigate","includeSpecial":true}}
  ```

#### Filter Options

All ship query methods support these boolean flags:
- `includeFaction`: Include faction ships
- `includeT2`: Include Tech II ships
- `includeT3`: Include Tech III ships
- `includeSpecial`: Include special edition ships

### Example Session

```bash
# Start the server
python mcp_server.py --stdio

# In another terminal, send requests via STDIO
echo '{"jsonrpc":"2.0","id":1,"method":"ping"}' | python mcp_server.py --stdio
```

### SSE Web Interface

When running with `--sse`, access the server at:
- **Events endpoint**: `http://127.0.0.1:8765/events`
- **Broadcast events**: Server broadcasts ship queries and responses

## Data Documentation

### Available Datasets

See [`DATA.md`](DATA.md) for a complete inventory of all data sets including:

- Plain English descriptions
- UML relationship diagrams
- Field specifications
- Usage examples

### Key Relationships

- `categories` → `groups` → `types`
- `types` → `typeDogma` → `dogmaAttributes`
- `mapRegions` → `mapConstellations` → `mapSolarSystems`
- `npcCorporations` → `npcStations`

### Generating Diagrams

```bash
make diagrams  # Requires mermaid-cli
```

This creates PNG and SVG versions of the UML diagrams in `diagrams/`.

## Development

### Running Tests

```bash
python -m unittest discover
```

### Project Structure

```
SSwES/
├── mcp_server.py           # Main MCP server
├── test_mcp_server.py      # Unit tests
├── DATA.md                  # Data documentation
├── diagrams/                # UML diagram sources
├── scripts/                 # Utility scripts
├── eve-online-static-data-jsonl/  # SDE data (not in repo)
└── README.md               # This file
```

### Adding New Methods

1. Add the method handler in `MCPServer.handle_message()`
2. Implement the logic in a dedicated method
3. Add unit tests in `test_mcp_server.py`
4. Update this README with usage examples

## License

See [LICENSE](LICENSE) for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## Related Resources

- [EVE Online Developers](https://developers.eveonline.com/)
- [MCP Specification](https://modelcontextprotocol.io/)
- [EVE Online Static Data Export](https://developers.eveonline.com/static-data)
