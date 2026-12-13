"""Inspect the Pages policy without invoking any deployment action."""
from pathlib import Path
import unittest

import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


class Publication(unittest.TestCase):
    def test_only_manual_owner_approval_on_main(self):
        # BaseLoader reads the key "on" literally under YAML 1.1.
        doc = yaml.load((WORKFLOWS / "pages.yml").read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(list(doc["on"]), ["workflow_dispatch"])
        approval = doc["on"]["workflow_dispatch"]["inputs"]["approve_public_launch"]
        self.assertEqual((approval["type"], approval["required"], approval["default"]), ("boolean", "true", "false"))
        self.assertEqual(list(doc["jobs"]), ["deploy"])
        self.assertEqual(doc["jobs"]["deploy"]["if"].split(" && "), [
            "github.event_name == 'workflow_dispatch'",
            "github.ref == 'refs/heads/main'",
            "github.actor == github.repository_owner",
            "github.triggering_actor == github.repository_owner",
            "inputs.approve_public_launch == true",
            "github.run_attempt == 1",
        ])

    def test_other_workflows_cannot_write_pages(self):
        for path in WORKFLOWS.glob("*.y*ml"):
            if path.name != "pages.yml":
                text = path.read_text()
                self.assertNotIn("actions/deploy-pages@", text)
                self.assertNotRegex(text, r"pages:\s*write|permissions:\s*write-all")
