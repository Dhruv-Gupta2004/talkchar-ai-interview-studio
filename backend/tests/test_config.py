"""Tests for LLM provider selection and credential validation."""

import unittest
from dataclasses import replace
from unittest.mock import patch

from config import (
    get_frontend_origins,
    get_genai_client,
    get_settings,
    resolve_llm_provider,
)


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

    def test_google_client_can_select_a_configured_backup_provider(self) -> None:
        settings = replace(
            self.settings,
            LLM_PROVIDER="groq",
            GEMINI_API_KEY="test-gemini-key",
        )
        with (
            patch("config.get_settings", return_value=settings),
            patch("config.genai.Client") as client_factory,
        ):
            get_genai_client("gemini_api")

        client_factory.assert_called_once_with(api_key="test-gemini-key")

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


class FrontendOriginsTests(unittest.TestCase):
    def test_defaults_allow_local_vite_origins(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(
                get_frontend_origins(),
                ("http://localhost:5173", "http://127.0.0.1:5173"),
            )

    def test_trims_trailing_slashes_and_removes_duplicates(self) -> None:
        with patch.dict(
            "os.environ",
            {
                "FRONTEND_ORIGINS": (
                    " https://talkchar.vercel.app/ , "
                    "http://localhost:5173,https://talkchar.vercel.app "
                )
            },
        ):
            self.assertEqual(
                get_frontend_origins(),
                ("https://talkchar.vercel.app", "http://localhost:5173"),
            )

    def test_rejects_an_empty_origin_list(self) -> None:
        with patch.dict("os.environ", {"FRONTEND_ORIGINS": " , "}):
            with self.assertRaisesRegex(RuntimeError, "FRONTEND_ORIGINS"):
                get_frontend_origins()

    def test_rejects_a_wildcard_origin(self) -> None:
        with patch.dict("os.environ", {"FRONTEND_ORIGINS": "*"}):
            with self.assertRaisesRegex(RuntimeError, "explicit origins"):
                get_frontend_origins()


if __name__ == "__main__":
    unittest.main()
