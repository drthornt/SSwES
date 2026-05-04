#!/usr/bin/env python3
"""Minimal MCP server supporting STDIO and SSE transports.

Usage:
    python mcp_server.py --stdio --sse --host 127.0.0.1 --port 8765

This server reads JSON messages from stdin and writes JSON replies to stdout.
It also exposes an SSE endpoint at /events for browser or HTTP clients.
"""

import argparse
import json
import os
import pathlib
import queue
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MCPServer:
    def __init__(self, data_dir=None):
        self._clients = []
        self._clients_lock = threading.Lock()
        self._next_id = 1
        if data_dir is None:
            data_dir = pathlib.Path(__file__).resolve().parent / "eve-online-static-data-jsonl"
        self._data_dir = pathlib.Path(data_dir)

    def handle_message(self, message, transport="stdio"):
        if not isinstance(message, dict):
            return self._error_response(None, -32600, "Invalid Request")

        if "method" in message:
            method = message["method"]
            request_id = message.get("id")
            params = message.get("params")

            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "capabilities": {
                            "stdio": True,
                            "sse": True,
                        }
                    },
                }
                return response

            if method == "ping":
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": "pong",
                }

            if method == "broadcast":
                payload = {
                    "event": "broadcast",
                    "source": transport,
                    "data": params,
                }
                self.broadcast_event(payload)
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": "broadcasted",
                }

            if method == "echo":
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "echo": params,
                        "from": transport,
                    },
                }

            if method == "getShipByID":
                if not isinstance(params, dict):
                    return self._error_response(request_id, -32602, "Params must be an object")
                ship_id = params.get("id") if "id" in params else params.get("shipID")
                if ship_id is None:
                    return self._error_response(request_id, -32602, "Missing required param 'id' or 'shipID'")
                ship_record, error = self.get_ship_by_id(ship_id)
                if error is not None:
                    return self._error_response(request_id, -32602, error)
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": ship_record,
                }

            if method == "getShipByName":
                if not isinstance(params, dict):
                    return self._error_response(request_id, -32602, "Params must be an object")
                name = params.get("name")
                if not isinstance(name, str) or not name.strip():
                    return self._error_response(request_id, -32602, "Missing required param 'name'")
                result = self.get_ships_by_name(
                    name,
                    include_faction=bool(params.get("includeFaction", False)),
                    include_t2=bool(params.get("includeT2", False)),
                    include_t3=bool(params.get("includeT3", False)),
                    include_special=bool(params.get("includeSpecial", False)),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": result,
                }

            if method == "getShipsByHull":
                if not isinstance(params, dict):
                    return self._error_response(request_id, -32602, "Params must be an object")
                hull = params.get("hull")
                if not isinstance(hull, str) or not hull.strip():
                    return self._error_response(request_id, -32602, "Missing required param 'hull'")
                result = self.get_ships_by_hull(
                    hull,
                    include_faction=bool(params.get("includeFaction", False)),
                    include_t2=bool(params.get("includeT2", False)),
                    include_t3=bool(params.get("includeT3", False)),
                    include_special=bool(params.get("includeSpecial", False)),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": result,
                }

            return self._error_response(request_id, -32601, f"Method '{method}' not found")

        return self._error_response(message.get("id"), -32600, "Request must contain a method")

    def _error_response(self, request_id, code, message):
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": code,
                "message": message,
            },
        }

    def _load_jsonl_record(self, filename, key):
        path = self._data_dir / filename
        if not path.exists():
            return None
        try:
            key = int(key)
        except (TypeError, ValueError):
            return None
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if obj.get("_key") == key:
                    return obj
        return None

    def get_ship_by_id(self, ship_id):
        type_record = self._load_jsonl_record("types.jsonl", ship_id)
        if type_record is None:
            return None, f"Ship type with ID {ship_id} not found"

        group_id = type_record.get("groupID")
        if group_id is None:
            return None, "Type record is missing groupID"

        group_record = self._load_jsonl_record("groups.jsonl", group_id)
        if group_record is None:
            return None, f"Group with ID {group_id} not found"

        category_id = group_record.get("categoryID")
        if category_id != 6:
            return None, f"Type {ship_id} is not a ship (categoryID={category_id})"

        category_record = self._load_jsonl_record("categories.jsonl", category_id)
        ship_summary = {
            "type": type_record,
            "group": group_record,
            "category": category_record,
        }
        return ship_summary, None

    def _is_ship_group(self, group_obj):
        return group_obj is not None and group_obj.get("categoryID") == 6

    def _is_special_group(self, group_obj):
        if not group_obj:
            return False
        name = group_obj.get("name", {}).get("en", "").lower()
        return any(keyword in name for keyword in ["special", "edition", "yacht", "prototype"])

    def _ship_filters_match(self, type_obj, group_obj, include_faction, include_t2, include_t3, include_special):
        if not type_obj or not group_obj:
            return False

        meta_group = type_obj.get("metaGroupID")
        is_faction = meta_group == 4
        is_t2 = meta_group == 2
        is_t3 = meta_group == 14
        is_special = self._is_special_group(group_obj)

        if is_faction and not include_faction:
            return False
        if is_t2 and not include_t2:
            return False
        if is_t3 and not include_t3:
            return False
        if is_special and not include_special:
            return False

        if not any([include_faction, include_t2, include_t3, include_special]):
            return not (is_faction or is_t2 or is_t3 or is_special)

        return True

    def _ship_result(self, type_obj, group_obj):
        category = self._load_jsonl_record("categories.jsonl", group_obj.get("categoryID"))
        return {
            "type": type_obj,
            "group": group_obj,
            "category": category,
        }

    def _ship_name_matches(self, type_obj, name_query):
        name_query = name_query.strip().lower()
        if not name_query:
            return False
        for value in type_obj.get("name", {}).values():
            if isinstance(value, str) and name_query in value.lower():
                return True
        return False

    def _hull_keywords(self, hull):
        hull = hull.strip().lower()
        groups = {
            "frigate": ["frigate", "interceptor", "covert ops", "stealth bomber", "attack frigate", "expedition frigate", "logistics frigate", "assault frigate", "combat recon ship", "interdictor", "tactical destroyer"],
            "cruiser": ["cruiser", "battlecruiser", "command ship", "black ops", "strategic cruiser", "force recon ship", "combat battlecruiser", "heavy assault cruiser", "heavy interdiction cruiser", "logistics"],
            "battleship": ["battleship", "elite battleship", "dreadnought", "carrier", "supercarrier", "marauder", "freighter", "titan"],
        }
        return groups.get(hull, [hull])

    def _collect_ship_results(self, hull_keywords, include_faction, include_t2, include_t3, include_special):
        ship_groups = {}
        with (self._data_dir / "groups.jsonl").open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                group_obj = json.loads(line)
                if not self._is_ship_group(group_obj):
                    continue
                group_name = group_obj.get("name", {}).get("en", "").lower()
                if any(keyword in group_name for keyword in hull_keywords):
                    ship_groups[group_obj["_key"]] = group_obj

        results = []
        with (self._data_dir / "types.jsonl").open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                type_obj = json.loads(line)
                group_obj = ship_groups.get(type_obj.get("groupID"))
                if group_obj is None:
                    continue
                if self._ship_filters_match(type_obj, group_obj, include_faction, include_t2, include_t3, include_special):
                    results.append(self._ship_result(type_obj, group_obj))
        return results

    def get_ships_by_hull(self, hull, include_faction=False, include_t2=False, include_t3=False, include_special=False):
        hull_keywords = self._hull_keywords(hull)
        ships = self._collect_ship_results(hull_keywords, include_faction, include_t2, include_t3, include_special)
        return {"hull": hull, "ships": ships, "count": len(ships)}

    def get_ships_by_name(self, name, include_faction=False, include_t2=False, include_t3=False, include_special=False):
        matches = []
        with (self._data_dir / "groups.jsonl").open("r", encoding="utf-8") as f:
            groups = {obj["_key"]: obj for line in f if line.strip() for obj in [json.loads(line)] if self._is_ship_group(obj)}

        with (self._data_dir / "types.jsonl").open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                type_obj = json.loads(line)
                if not self._ship_name_matches(type_obj, name):
                    continue
                group_obj = groups.get(type_obj.get("groupID"))
                if group_obj is None:
                    continue
                if self._ship_filters_match(type_obj, group_obj, include_faction, include_t2, include_t3, include_special):
                    matches.append(self._ship_result(type_obj, group_obj))
        return {"query": name, "ships": matches, "count": len(matches)}

    def create_event(self, event):
        return {
            "type": "mcp.event",
            "event": event,
            "timestamp": int(time.time() * 1000),
        }

    def broadcast_event(self, payload):
        event = self.create_event(payload)
        with self._clients_lock:
            for client in list(self._clients):
                try:
                    client.put(event, block=False)
                except queue.Full:
                    continue

    def register_client(self, client_queue):
        with self._clients_lock:
            self._clients.append(client_queue)

    def unregister_client(self, client_queue):
        with self._clients_lock:
            if client_queue in self._clients:
                self._clients.remove(client_queue)


class SSEHandler(BaseHTTPRequestHandler):
    server_version = "MCP-SSE/1.0"

    def log_message(self, format, *args):
        return

    def end_headers(self):
        super().end_headers()
        try:
            self.wfile.flush()
        except BrokenPipeError:
            pass

    def do_GET(self):
        if self.path != "/events":
            self.send_error(404, "Not Found")
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        q = queue.Queue()
        self.server.register_client(q)

        try:
            self._send_comment("connected")
            while True:
                try:
                    event = q.get(timeout=5)
                    self._send_event(event)
                except queue.Empty:
                    self._send_comment("keepalive")
                if self.wfile.closed:
                    break
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            self.server.unregister_client(q)

    def _send_comment(self, text):
        payload = f": {text}\n\n".encode("utf-8")
        self.wfile.write(payload)
        self.wfile.flush()

    def _send_event(self, event_data):
        payload = f"data: {json.dumps(event_data)}\n\n".encode("utf-8")
        self.wfile.write(payload)
        self.wfile.flush()


class SSEHTTPServer(ThreadingHTTPServer):
    def __init__(self, server_address, RequestHandlerClass, mcp_server):
        super().__init__(server_address, RequestHandlerClass)
        self.mcp_server = mcp_server

    def register_client(self, client_queue):
        self.mcp_server.register_client(client_queue)

    def unregister_client(self, client_queue):
        self.mcp_server.unregister_client(client_queue)


def run_sse_server(host, port, mcp_server):
    server = SSEHTTPServer((host, port), SSEHandler, mcp_server)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"SSE server listening at http://{host}:{port}/events", file=sys.stderr)
    return server


def run_stdio_loop(mcp_server):
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            error = mcp_server._error_response(None, -32700, "Parse error")
            _write_stdio_message(error)
            continue

        response = mcp_server.handle_message(message, transport="stdio")
        if response is not None:
            _write_stdio_message(response)


def _write_stdio_message(message):
    sys.stdout.write(json.dumps(message, separators=(',', ':')) + "\n")
    sys.stdout.flush()


def parse_args():
    parser = argparse.ArgumentParser(description="Minimal MCP server with STDIO and SSE transports.")
    parser.add_argument("--stdio", action="store_true", help="Enable STDIO transport")
    parser.add_argument("--sse", action="store_true", help="Enable SSE transport")
    parser.add_argument("--host", default="127.0.0.1", help="SSE host address")
    parser.add_argument("--port", type=int, default=8765, help="SSE port")
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.stdio and not args.sse:
        print("Please enable at least one transport: --stdio or --sse", file=sys.stderr)
        raise SystemExit(1)

    mcp_server = MCPServer()

    if args.sse:
        run_sse_server(args.host, args.port, mcp_server)

    if args.stdio:
        try:
            run_stdio_loop(mcp_server)
        except KeyboardInterrupt:
            pass

    if args.sse:
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
