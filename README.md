# SSwES
Spread Sheet with Extra Steps - and MCP for EveOnline SDE

## MCP Server

This repository includes a minimal Python MCP server implementation in `mcp_server.py`.
It supports:

- `STDIO` transport for JSON-based request/response communication
- `SSE` transport via an HTTP endpoint at `/events`

## Setup - Fetch the SDE

you will need to get foryourself the static data export from CCP:

https://developers.eveonline.com/static-data

down load the json version. Unzip to a folder called "eveonline-static-data-jsonl" and put it in the same directory as this project.

note that the directory will be ignored by git and should not be included in this project.

## Usage

Run the server with either transport, or both:

```bash
python mcp_server.py --stdio --sse
```

Example request over STDIO:

```json
{"jsonrpc":"2.0","id":1,"method":"ping"}
```

Example response:

```json
{"jsonrpc":"2.0","id":1,"result":"pong"}
```

Example ship lookup request:

```json
{"jsonrpc":"2.0","id":2,"method":"getShipByID","params":{"id":29986}}
```

Example ship lookup response:

```json
{"jsonrpc":"2.0","id":2,"result":{"type":{"_key":29986,"groupID":...},"group":{"categoryID":6,...},"category":{"_key":6,...}}}
```

## Tests

Run the unit tests with:

```bash
python -m unittest discover
```
