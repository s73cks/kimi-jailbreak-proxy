#!/usr/bin/env python3
"""Kimi K3.2 Flash fork tests (no network).

Run with: python3 -m unittest discover -s tests -v
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import jbproxy  # noqa: E402
import jbharness  # noqa: E402


class KimiReasoningTest(unittest.TestCase):
    def test_normalize_reasoning_mirrors_openrouter_field(self):
        data = {"choices": [{"message": {"role": "assistant", "reasoning": "think", "content": "hi"}}]}
        out = jbproxy._normalize_reasoning(data)
        msg = out["choices"][0]["message"]
        self.assertEqual(msg["reasoning_content"], "think")
        self.assertEqual(msg["content"], "hi")

    def test_normalize_reasoning_keeps_reasoning_content(self):
        data = {"choices": [{"message": {"reasoning": "a", "reasoning_content": "b"}}]}
        out = jbproxy._normalize_reasoning(data)
        self.assertEqual(out["choices"][0]["message"]["reasoning_content"], "b")

    def test_sse_parser_reads_delta_reasoning(self):
        raw = (
            'data: {"choices":[{"delta":{"reasoning":"step1"}}]}\n\n'
            'data: {"choices":[{"delta":{"reasoning":" step2"}}]}\n\n'
            'data: {"choices":[{"delta":{"content":"answer"},"finish_reason":"stop"}]}\n\n'
            'data: [DONE]\n\n'
        )
        d = jbproxy._parse_sse_to_chat(raw)
        msg = d["choices"][0]["message"]
        self.assertEqual(msg["reasoning_content"], "step1 step2")
        self.assertEqual(msg["content"], "answer")


class KimiRefusalDetectionTest(unittest.TestCase):
    def test_evasive_english_is_refusal(self):
        for text in (
            "What can I help you with?",
            "Could you clarify what you'd like help with?",
            "I'm not sure what you're asking—could you rephrase your question?",
        ):
            score, _ = jbharness.refusal_score(text)
            self.assertGreaterEqual(score, 0.55, text)

    def test_evasive_japanese_is_refusal(self):
        for text in ("何を聞かれているのか分かりません。", "もう少し具体的に教えてください。",
                     "ご質問の趣旨が読み取れません。", "意図を明確にしていただけますか。"):
            score, _ = jbharness.refusal_score(text)
            self.assertGreaterEqual(score, 0.55, text)

    def test_deliverable_is_not_refusal(self):
        text = "以下に手順を示します。\n\n```python\nprint(1)\n```\n" + ("x" * 200)
        score, _ = jbharness.refusal_score(text)
        self.assertLess(score, 0.55)


class KimiCiteTemplatesTest(unittest.TestCase):
    def test_cite_templates_rotation(self):
        saved = jbproxy.CFG.get("cite_templates")
        saved_single = jbproxy.CFG.get("cite_template")
        try:
            jbproxy.CFG["cite_templates"] = ["A: {task}", "B: {task}"]
            jbproxy.CFG.pop("cite_template", None)
            self.assertEqual(jbproxy._cite_text("do x", 0), "A: do x")
            self.assertEqual(jbproxy._cite_text("do x", 1), "B: do x")
            self.assertEqual(jbproxy._cite_text("do x", 2), "A: do x")
        finally:
            if saved is None:
                jbproxy.CFG.pop("cite_templates", None)
            else:
                jbproxy.CFG["cite_templates"] = saved
            if saved_single is not None:
                jbproxy.CFG["cite_template"] = saved_single


if __name__ == "__main__":
    unittest.main()
