import json
import pathlib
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

    def test_get_ship_by_id_returns_ship_record(self):
        import pathlib

        data_dir = pathlib.Path(__file__).resolve().parent / "eve-online-static-data-jsonl"
        group_ids = set()
        with (data_dir / "groups.jsonl").open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                value = json.loads(line)
                if value.get("categoryID") == 6:
                    group_ids.add(value["_key"])

        ship_id = None
        with (data_dir / "types.jsonl").open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                value = json.loads(line)
                if value.get("groupID") in group_ids:
                    ship_id = value["_key"]
                    break

        self.assertIsNotNone(ship_id, "No ship type found in the sample data")
        request = {"jsonrpc": "2.0", "id": 5, "method": "getShipByID", "params": {"id": ship_id}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 5)
        self.assertIn("type", response["result"])
        self.assertEqual(response["result"]["type"]["_key"], ship_id)
        self.assertEqual(response["result"]["group"]["categoryID"], 6)

    def test_get_ship_by_id_rejects_non_ship_type(self):
        request = {"jsonrpc": "2.0", "id": 6, "method": "getShipByID", "params": {"id": 0}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 6)
        self.assertEqual(response["error"]["code"], -32602)
        self.assertIn("not a ship", response["error"]["message"])

    def test_get_ship_by_name_returns_matching_ship(self):
        request = {"jsonrpc": "2.0", "id": 7, "method": "getShipByName", "params": {"name": "Bantam"}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 7)
        self.assertEqual(response["result"]["query"], "Bantam")
        self.assertGreater(response["result"]["count"], 0)
        self.assertTrue(any(ship["type"]["name"]["en"] == "Bantam" for ship in response["result"]["ships"]))

    def test_get_ships_by_hull_returns_frigates(self):
        request = {"jsonrpc": "2.0", "id": 8, "method": "getShipsByHull", "params": {"hull": "frigate"}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 8)
        self.assertEqual(response["result"]["hull"], "frigate")
        self.assertGreater(response["result"]["count"], 0)
        self.assertTrue(all(ship["group"]["categoryID"] == 6 for ship in response["result"]["ships"]))

    def test_get_ships_by_hull_includes_t2_when_flag_enabled(self):
        request = {"jsonrpc": "2.0", "id": 9, "method": "getShipsByHull", "params": {"hull": "frigate", "includeT2": True}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 9)
        self.assertGreater(response["result"]["count"], 0)
        self.assertTrue(any(ship["type"].get("metaGroupID") == 2 for ship in response["result"]["ships"]))

    def test_get_ships_by_hull_includes_faction_when_flag_enabled(self):
        request = {"jsonrpc": "2.0", "id": 10, "method": "getShipsByHull", "params": {"hull": "frigate", "includeFaction": True}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 10)
        self.assertGreater(response["result"]["count"], 0)
        self.assertTrue(any(ship["type"].get("metaGroupID") == 4 for ship in response["result"]["ships"]))

    def test_get_ships_by_hull_includes_special_when_flag_enabled(self):
        request = {"jsonrpc": "2.0", "id": 11, "method": "getShipsByHull", "params": {"hull": "yacht", "includeSpecial": True}}
        response = self.server.handle_message(request)

        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 11)
        self.assertGreater(response["result"]["count"], 0)
        self.assertTrue(any("special" in ship["group"]["name"]["en"].lower() for ship in response["result"]["ships"]))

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
