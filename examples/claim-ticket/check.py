"""Exercise the example contract and its SQLite write path with independent callers."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier
import unittest


SUITE = Path(__file__).resolve().parents[2]
CONTRACT = json.loads((SUITE / "skills/project-api/references/claim-ticket.openapi.json").read_text(encoding="utf-8"))
CLAIM_SQL = (SUITE / "skills/project-backend/references/claim.sql").read_text(encoding="utf-8")
ROUTE = "/workspaces/{workspaceId}/tickets/{ticketId}"
# These fixtures stand in for an already authenticated identity and its memberships.
MEMBERS = {"alice": {"support": "writer"}, "bob": {"support": "writer"},
           "reader": {"support": "reader"}, "remote": {"other": "writer"}}


def ticket(db, workspace, ticket_id):
    row = db.execute(
        "SELECT state, owner_id FROM tickets WHERE workspace_id = ? AND ticket_id = ?",
        (workspace, ticket_id),
    ).fetchone()
    if row is None:
        return None
    return {"workspaceId": workspace, "ticketId": ticket_id, "state": row[0], "ownerId": row[1]}


def handle(path, operation, actor, workspace="support", ticket_id="42"):
    if actor not in MEMBERS:
        return 401, {"code": "UNAUTHENTICATED"}
    role = MEMBERS[actor].get(workspace)
    if role is None:
        return 404, {"code": "TICKET_NOT_FOUND"}

    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        if operation == "get":
            resource = ticket(db, workspace, ticket_id)
            if resource is None:
                return 404, {"code": "TICKET_NOT_FOUND"}
            return 200, resource
        if operation != "claim":
            raise ValueError(f"Unknown example operation: {operation}")

        db.execute("BEGIN IMMEDIATE")
        if role != "writer":
            if ticket(db, workspace, ticket_id) is None:
                return 404, {"code": "TICKET_NOT_FOUND"}
            return 403, {"code": "CLAIM_FORBIDDEN"}
        db.execute(CLAIM_SQL, {"workspace_id": workspace, "ticket_id": ticket_id, "actor_id": actor})
        resource = ticket(db, workspace, ticket_id)
        if resource is None:
            return 404, {"code": "TICKET_NOT_FOUND"}
        if resource["ownerId"] != actor:
            return 409, {"code": "ALREADY_CLAIMED"}
        return 200, resource


class ClaimContract(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="claim-example-")
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "tickets.sqlite"
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""
                CREATE TABLE tickets (
                  workspace_id TEXT NOT NULL, ticket_id TEXT NOT NULL,
                  state TEXT NOT NULL, owner_id TEXT,
                  PRIMARY KEY (workspace_id, ticket_id),
                  CHECK ((state = 'open' AND owner_id IS NULL)
                      OR (state = 'claimed' AND owner_id IS NOT NULL))
                )
            """)
            db.executemany("INSERT INTO tickets VALUES (?, '42', 'open', NULL)", [("support",), ("other",)])

    def request(self, operation, actor, workspace="support", ticket_id="42"):
        status, body = handle(self.path, operation, actor, workspace, ticket_id)
        method, route = ("get", ROUTE) if operation == "get" else ("post", ROUTE + "/claim")
        response = CONTRACT["paths"][route][method]["responses"][str(status)]
        response_key = response["$ref"].split("/")[-1]
        media = CONTRACT["components"]["responses"][response_key]["content"]["application/json"]
        schema = CONTRACT["components"]["schemas"][media["schema"]["$ref"].split("/")[-1]]
        self.assertTrue(set(schema["required"]) <= body.keys())
        if status != 200:
            self.assertEqual(media["example"]["code"], body["code"])
        return status, body

    def test_claim_is_visible_on_a_new_connection(self):
        self.assertEqual(self.request("get", "alice")[1]["state"], "open")
        example = CONTRACT["components"]["responses"]["Ticket"]["content"]["application/json"]["example"]
        self.assertEqual(self.request("claim", "alice"), (200, example))
        self.assertEqual(self.request("get", "alice"), (200, example))

    def test_owner_retry(self):
        first = self.request("claim", "alice")
        self.assertEqual(first[0], 200)
        self.assertEqual(self.request("claim", "alice"), first)

    def test_another_actor_cannot_overwrite_the_owner(self):
        self.request("claim", "alice")
        self.assertEqual(self.request("claim", "bob"), (409, {"code": "ALREADY_CLAIMED"}))
        self.assertEqual(self.request("get", "bob")[1]["ownerId"], "alice")

    def test_visible_read_only_ticket(self):
        self.assertEqual(self.request("claim", "reader")[0], 403)
        self.assertIsNone(self.request("get", "reader")[1]["ownerId"])

    def test_unknown_ticket_and_scoped_access(self):
        self.assertEqual(self.request("claim", "alice", ticket_id="missing")[0], 404)
        self.assertEqual(self.request("claim", "reader", ticket_id="missing")[0], 404)
        self.assertEqual(self.request("claim", "alice", workspace="other")[0], 404)
        self.request("claim", "alice")
        self.assertIsNone(self.request("get", "remote", workspace="other")[1]["ownerId"])

    def test_missing_identity(self):
        self.assertEqual(self.request("claim", None)[0], 401)
        self.assertEqual(self.request("get", None)[0], 401)
        self.assertIsNone(self.request("get", "alice")[1]["ownerId"])

    def test_two_connections_compete(self):
        start = Barrier(2)
        def claim_as(actor):
            start.wait(timeout=10)
            return actor, self.request("claim", actor)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = dict(pool.map(claim_as, ("alice", "bob")))
        self.assertEqual(sorted(status for status, _ in results.values()), [200, 409])
        winner = next(actor for actor, reply in results.items() if reply[0] == 200)
        self.assertEqual(self.request("get", "alice")[1]["ownerId"], winner)


if __name__ == "__main__":
    unittest.main(verbosity=2)
