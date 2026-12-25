from __future__ import annotations

import json
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = REPO_ROOT / "workflows"


class TestWorkflows(unittest.TestCase):
    def test_root_workflow_preserved(self):
        root_wf = REPO_ROOT / "workflow.json"
        self.assertTrue(root_wf.is_file())
        data = json.loads(root_wf.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 0.4)
        self.assertEqual(len(data["nodes"]), 7)
        self.assertEqual(root_wf.stat().st_size, 613)

    def test_all_categorized_workflows_valid_and_wired(self):
        expected_cats = {"video", "text-to-image", "image-to-image", "upscale-and-control"}
        files = sorted(WORKFLOWS_DIR.rglob("*.json"))
        self.assertGreaterEqual(len(files), 12)

        seen_cats = {f.relative_to(WORKFLOWS_DIR).parts[0] for f in files}
        self.assertTrue(expected_cats.issubset(seen_cats), f"Missing categories: {expected_cats - seen_cats}")

        required_keys = {"nodes", "links", "last_node_id", "last_link_id", "version"}
        for wf_path in files:
            with self.subTest(workflow=wf_path.relative_to(REPO_ROOT).as_posix()):
                data = json.loads(wf_path.read_text(encoding="utf-8"))
                self.assertTrue(required_keys.issubset(data.keys()))

                nodes = data["nodes"]
                links = data["links"]
                self.assertGreaterEqual(len(nodes), 5)
                self.assertGreaterEqual(len(links), 4)

                node_map = {}
                for node in nodes:
                    nid = node["id"]
                    self.assertNotIn(nid, node_map, f"Duplicate node id {nid}")
                    self.assertLessEqual(nid, data["last_node_id"])
                    node_map[nid] = node

                seen_link_ids = set()
                for link in links:
                    lid, src_id, src_slot, dst_id, dst_slot, link_type = link
                    self.assertNotIn(lid, seen_link_ids, f"Duplicate link id {lid}")
                    self.assertLessEqual(lid, data["last_link_id"])
                    seen_link_ids.add(lid)

                    self.assertIn(src_id, node_map)
                    self.assertIn(dst_id, node_map)
                    src_out = node_map[src_id]["outputs"][src_slot]
                    dst_in = node_map[dst_id]["inputs"][dst_slot]

                    self.assertIn(lid, src_out["links"])
                    self.assertEqual(src_out["type"], link_type)
                    self.assertEqual(dst_in["link"], lid)
                    self.assertEqual(dst_in["type"], link_type)


if __name__ == "__main__":
    unittest.main()
