"""serve/test_system_prefix.py - the local `system_prompt_prefix` patch (with_system_prefix), no GPU needed.
    python -m unittest serve.test_system_prefix -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server import with_system_prefix  # noqa: E402

P = "PFX"


class WithSystemPrefix(unittest.TestCase):
    def check(self, messages, want):
        before = repr(messages)
        self.assertEqual(with_system_prefix(messages, P), want)
        self.assertEqual(repr(messages), before, "the request's own messages must not change")

    def test_no_system_turn_inserts_one(self):
        self.check([{"role": "user", "content": "hi"}],
                   [{"role": "system", "content": P}, {"role": "user", "content": "hi"}])

    def test_string_system_turn_gets_prefix(self):
        self.check([{"role": "system", "content": "SOUL"}, {"role": "user", "content": "x"}],
                   [{"role": "system", "content": P + "\n\nSOUL"}, {"role": "user", "content": "x"}])

    def test_blank_system_turn_becomes_prefix(self):
        self.check([{"role": "system", "content": "  "}], [{"role": "system", "content": P}])

    def test_parts_system_turn_gets_first_text_part(self):
        self.check([{"role": "system", "content": [{"type": "text", "text": "A"}]}],
                   [{"role": "system", "content": [{"type": "text", "text": P}, {"type": "text", "text": "A"}]}])

    def test_developer_role_counts_as_system(self):
        self.check([{"role": "developer", "content": "D"}], [{"role": "developer", "content": P + "\n\nD"}])

    def test_empty_list(self):
        self.check([], [{"role": "system", "content": P}])

    def test_no_prefix_returns_messages_unchanged(self):
        msgs = [{"role": "user", "content": "a"}]
        self.assertIs(with_system_prefix(msgs, ""), msgs)


if __name__ == "__main__":
    unittest.main()
