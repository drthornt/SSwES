import json
import queue
import unittest

from mcp_server import MCPServer


class MCPServerTests(unittest.TestCase):
    def setUp(self):
        self.server = MCPServer()

    def test_initialize_returns_capabilities(self):
        request = {"jsonrpc": "2.0", "id": 1, "method": "initialize"}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 1)
        self.assertIsInstance(response["result"], dict)
        self.assertTrue(response["result"]["capabilities"]["stdio"])
        self.assertTrue(response["result"]["capabilities"]["sse"])

    def test_ping_returns_pong(self):
        request = {"jsonrpc": "2.0", "id": 2, "method": "ping"}
        response = self.server.handle_message(request)

        self.assertEqual(response, {"jsonrpc": "2.0", "id": 2, "result": "pong"})

    def test_echo_returns_params_and_transport(self):
        request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "echo",
            "params": {"value": 42},
        }
        response = self.server.handle_message(request, transport="stdio")

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 3)
        self.assertEqual(response["result"], {"echo": {"value": 42}, "from": "stdio"})

    def test_unknown_method_returns_error(self):
        request = {"jsonrpc": "2.0", "id": 4, "method": "unknown"}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 4)
        self.assertIn("error", response)
        self.assertEqual(response["error"]["code"], -32601)

    def test_invalid_request_returns_parse_error(self):
        response = self.server.handle_message("not a dict")

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertIsNone(response["id"])
        self.assertEqual(response["error"]["code"], -32600)

    def test_broadcast_event_delivers_to_registered_clients(self):
        client_queue = queue.Queue()
        self.server.register_client(client_queue)

        payload = {"event": "broadcast", "data": {"message": "hello"}}
        self.server.broadcast_event(payload)

        delivered = client_queue.get(timeout=1)

        self.assertEqual(delivered["type"], "mcp.event")
        self.assertEqual(delivered["event"], payload)
        self.assertIsInstance(delivered["timestamp"], int)

    def test_register_and_unregister_client(self):
        client_queue = queue.Queue()
        self.server.register_client(client_queue)
        self.assertIn(client_queue, self.server._clients)

        self.server.unregister_client(client_queue)
        self.assertNotIn(client_queue, self.server._clients)


if __name__ == "__main__":
    unittest.main()
