"""Tests for LLM provider selection and credential validation."""

import unittest
from dataclasses import replace

from config import get_settings, resolve_llm_provider


class ResolveLlmProviderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = get_settings()

    def test_auto_ignores_example_project_and_selects_gemini(self) -> None:
        settings = replace(
            self.settings,
            LLM_PROVIDER="auto",
            GOOGLE_CLOUD_PROJECT="your-gcp-project-id",
            GEMINI_API_KEY="test-gemini-key",
            GROQ_API_KEY="",
        )

        self.assertEqual(resolve_llm_provider(settings), "gemini_api")

    def test_auto_ignores_example_project_and_falls_back_to_groq(self) -> None:
        settings = replace(
            self.settings,
            LLM_PROVIDER="auto",
            GOOGLE_CLOUD_PROJECT="your-gcp-project-id",
            GEMINI_API_KEY="",
            GROQ_API_KEY="test-groq-key",
        )

        self.assertEqual(resolve_llm_provider(settings), "groq")

    def test_auto_uses_real_vertex_project_first(self) -> None:
        settings = replace(
            self.settings,
            LLM_PROVIDER="auto",
            GOOGLE_CLOUD_PROJECT="talkchar-test-project",
            GEMINI_API_KEY="test-gemini-key",
        )

        self.assertEqual(resolve_llm_provider(settings), "vertex")

    def test_vertex_rejects_example_project(self) -> None:
        settings = replace(
            self.settings,
            LLM_PROVIDER="vertex",
            GOOGLE_CLOUD_PROJECT="your-gcp-project-id",
        )

        with self.assertRaisesRegex(RuntimeError, "requires a real GOOGLE_CLOUD_PROJECT"):
            resolve_llm_provider(settings)

    def test_auto_reports_missing_llm_credentials(self) -> None:
        settings = replace(
            self.settings,
            LLM_PROVIDER="auto",
            GOOGLE_CLOUD_PROJECT="your-gcp-project-id",
            GEMINI_API_KEY="",
            GROQ_API_KEY="",
        )

        with self.assertRaisesRegex(RuntimeError, "No LLM provider configured"):
            resolve_llm_provider(settings)


if __name__ == "__main__":
    unittest.main()
