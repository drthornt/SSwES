#!/usr/bin/env python3
"""Minimal MCP server supporting STDIO and SSE transports.

Usage:
    python mcp_server.py --stdio --sse --host 127.0.0.1 --port 8765

This server reads JSON messages from stdin and writes JSON replies to stdout.
It also exposes an SSE endpoint at /events for browser or HTTP clients.
"""

import argparse
import json
import queue
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MCPServer:
    def __init__(self):
        self._clients = []
        self._clients_lock = threading.Lock()
        self._next_id = 1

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
