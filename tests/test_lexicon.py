import unittest

from dah import lexicon as lx


class LexiconTests(unittest.TestCase):
    def test_weak_terms_and_number_waiver(self):
        lexicon = lx.build_lexicon({}, [])
        self.assertEqual(lx.weak_terms("It should be fast and user-friendly, etc.", lexicon),
                         ["user-friendly", "fast", "etc", "should"])
        self.assertEqual(lx.weak_terms("Must be fast: under 2 s at p95", lexicon), [])
        self.assertEqual(lx.weak_terms('A rep said "it is fast"', lexicon), [])

    def test_config_add_and_ignore(self):
        lexicon = lx.build_lexicon({"jargon": ["synergy"]}, ["fast"])
        self.assertEqual(lx.weak_terms("fast synergy", lexicon), ["synergy"])

    def test_numbers_skip_ids_dates_and_labels(self):
        text = "From 20 min to 2 by Q1 2027; p95 3 s on 4G; 24/7; 1,000 users; IN-001; 2027-03-31; 2.50 GB; 40%."
        self.assertEqual(lx.numbers(text), ["20", "2", "2027", "3", "1000", "2.5", "40"])

    def test_stems_align_inflections(self):
        self.assertEqual({lx.stem(w) for w in ("scan", "scanned", "scanning", "scans")}, {"scan"})
        self.assertEqual(lx.content_stems("BR-001: The system must open manuals"), {"open", "manual"})

    def test_placeholders(self):
        self.assertEqual(len(lx.PLACEHOLDER_RE.findall("TBD and {{title}} and [insert owner]")), 3)


if __name__ == "__main__":
    unittest.main()
