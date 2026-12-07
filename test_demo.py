import unittest
from demo import Runtime, conservative, setup


class Handoff(unittest.TestCase):
    def setUp(self):
        self.m, self.p, self.probes = setup()
        self.r = "rule:v1"
        self.a = Runtime("a", conservative)
        self.b = Runtime("b", conservative)
        self.case = self.probes[0][0]

    def test_runtime_change_requires_new_receipt(self):
        self.assertTrue(self.m.admit(self.r, self.p, self.a, self.probes))
        self.assertEqual(self.m.read(self.r, self.p, self.b, self.case), "blocked")
        self.assertTrue(self.m.admit(self.r, self.p, self.b, self.probes))
        self.assertEqual(self.m.read(self.r, self.p, self.b, self.case), "share")

    def test_exception_blind_candidate_rejected(self):
        b = Runtime("bad", lambda _: "share")
        self.assertFalse(self.m.admit(self.r, self.p, b, self.probes))

    def test_requires_both_positive_and_negative_probes(self):
        self.assertFalse(self.m.admit(self.r, self.p, self.a, self.probes[:1]))

    def test_scope_mismatch(self):
        self.m.admit(self.r, self.p, self.a, self.probes)
        self.assertEqual(self.m.read(self.r, "unrelated", self.a, self.case), "blocked")

    def test_transitive_revocation_does_not_resurrect_receipt(self):
        self.m.admit(self.r, self.p, self.a, self.probes)
        self.m.revoke("signed-policy-v1")
        self.assertEqual(self.m.read(self.r, self.p, self.a, self.case), "blocked")
        self.m.live_sources.add("signed-policy-v1")
        self.assertEqual(self.m.read(self.r, self.p, self.a, self.case), "blocked")


if __name__ == "__main__":
    unittest.main()
