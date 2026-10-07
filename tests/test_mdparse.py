import unittest
from pathlib import Path

from dah import mdparse
from dah.config import DEFAULTS

DOC = """---
spec: x
status: draft
---
# BRD
## Requirements
<!-- budget: 200 words
     multi-line comment -->
- **BR-001** (IN-001, BO-001): The service must let technicians open
  the correct manual by scanning a tag.
- BR-002: Second item. See IN-002.
  - nested continuation without an ID
- [x] T-001 (FR-001): done task
| AC-001 | (FR-001) Given x, when y, then z |
### FR-002 Heading item
Body mentions BR-001.
## Scope
Out of scope: IN-007 offline photos. Malformed FR-01 here.
```
- BR-999 inside code is ignored
```
"""


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.doc = mdparse.parse(DOC, Path("brd.md"), "brd", DEFAULTS["families"])
        self.items = {i.id: i for i in self.doc.items}

    def test_frontmatter(self):
        self.assertEqual(self.doc.meta, {"spec": "x", "status": "draft"})

    def test_definitions_and_continuations(self):
        self.assertEqual(list(self.items), ["BR-001", "BR-002", "T-001", "AC-001", "FR-002"])
        self.assertIn("scanning a tag", self.items["BR-001"].text)
        self.assertIn("nested continuation", self.items["BR-002"].text)
        self.assertEqual(self.items["BR-001"].line, 9)

    def test_references_exclude_own_id(self):
        self.assertEqual(self.items["BR-001"].refs, ["IN-001", "BO-001"])
        self.assertEqual(self.items["FR-002"].refs, ["BR-001"])

    def test_checkbox_and_table(self):
        self.assertTrue(self.items["T-001"].checked)
        self.assertEqual(self.items["AC-001"].refs, ["FR-001"])

    def test_prose_refs_malformed_and_code(self):
        self.assertEqual([p.id for p in self.doc.prose_refs], ["IN-007"])
        self.assertEqual(self.doc.malformed_ids, [("FR-01", 18)])
        self.assertNotIn("BR-999", self.items)

    def test_body_hash_ignores_frontmatter(self):
        other = DOC.replace("status: draft", "status: approved\napproved_by: Ana")
        parsed = mdparse.parse(other, Path("brd.md"), "brd", DEFAULTS["families"])
        self.assertEqual(parsed.body_sha, self.doc.body_sha)


if __name__ == "__main__":
    unittest.main()
