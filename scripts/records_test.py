"""What counts as somebody's word on a run recipe. Run: python3 scripts/records_test.py"""
import unittest

from records import tally


def said(who, system, works="yes", kind="User"):
    return {"user": {"login": who, "type": kind}, "created_at": "2026-12-24T10:00:00Z",
            "body": f"works: {works}\nsystem: {system}\nproton: standard\n"}


class Tally(unittest.TestCase):
    def test_every_kind_of_system_crumpet_fetch_names_is_counted(self):
        # As `system_of` in Crumpet Fetch's crates/fetch/src/runrecipe.rs writes them.
        for system in ("arch", "debian", "fedora", "suse", "alpine", "crumpetos", "other"):
            votes = tally([said(who, system) for who in "abc"])["votes"]
            self.assertEqual(votes, [{"system": system, "works": 3, "fails": 0}])

    def test_only_a_persons_latest_word_in_the_known_form_counts(self):
        comments = [said("a", "arch"), said("a", "arch", "no"), said("b", "plan9"), said("c", "arch", kind="Bot")]
        self.assertEqual(tally(comments)["votes"], [{"system": "arch", "works": 0, "fails": 1}])


if __name__ == "__main__":
    unittest.main()
