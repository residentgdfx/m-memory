import unittest
from admission import run, world, Policy, answer, history

class AdmissionTests(unittest.TestCase):
    def test_equal_actions_not_equal_calls(self):
        r = run()
        self.assertEqual(r["worlds"], 256)
        d = r["policy_arms"]
        self.assertEqual(d["bound"]["exact"], d["always"]["exact"])
        self.assertEqual(d["bound"]["exact"], d["bound"]["queries"])
        self.assertLess(d["bound"]["validation_calls_after_change"],
                        d["coarse"]["validation_calls_after_change"])
        self.assertGreater(d["transfer"]["wrong_use"], 0)
        self.assertGreater(d["transfer"]["false_refusal"], 0)

    def test_finance_dependency_without_order_update(self):
        (a, _, c), (n, _, k, intact, truth) = world(50, 300, 200, False, "finance_dependency")
        self.assertEqual(a.epoch, n.epoch)
        p = Policy("bound")
        self.assertEqual(p.use(a, c), answer("include", 300))
        self.assertEqual(p.use(n, k, intact), answer("exclude", 0))
        self.assertEqual(truth, answer("exclude", 0))

    def test_retroactive_cancellation_not_known_yet(self):
        events = [(5, "signed", 300), (20, "cancelled", 0)]
        self.assertEqual(history(events, 15), answer("history", ("signed", 300)))
        self.assertEqual(history(events, 20), answer("history", ("cancelled", 0)))

    def test_rule_tightening_is_not_blanket_rejection(self):
        for kind, expected in [("tighten_yes", answer("include", 300)),
                               ("tighten_no", answer("exclude", 0)),
                               ("tighten_pending", answer("review"))]:
            (a, _, c), (n, _, k, intact, truth) = world(50, 300, 200, True, kind)
            p = Policy("bound")
            p.use(a, c)
            self.assertEqual(p.use(n, k, intact), expected)
            self.assertEqual(truth, expected)

    def test_same_inputs_cannot_reveal_silent_revocation(self):
        self.assertEqual(run()["fault_injection"], {
            "version_reuse_with_visible_change": answer("exclude", 0),
            "silently_stale_snapshot": answer("include", 200),
            "signaled_gap": answer("review")})

if __name__ == "__main__":
    unittest.main()
