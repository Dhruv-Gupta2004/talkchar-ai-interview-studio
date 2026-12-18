"""Tests for transient LLM provider failover."""

import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import llm_service
from config import get_settings
from schemas import ResumeBlueprint, ScorecardResponse
from session_store import InterviewSession


class ProviderUnavailable(Exception):
    status_code = 503


def _session() -> InterviewSession:
    blueprint = ResumeBlueprint(
        candidate_name="Test Candidate",
        target_role="Backend Engineer",
        summary="Backend engineer with Python experience.",
        claimed_projects=[],
        tech_stack=["Python"],
        weak_spots=[],
        targeted_probes=["Describe a system you designed."],
    )
    return InterviewSession(
        session_id="test-session",
        candidate_name=blueprint.candidate_name,
        role="Backend Engineer",
        difficulty="standard",
        blueprint=blueprint,
    )


class LlmFailoverTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.settings = replace(
            get_settings(),
            LLM_PROVIDER="gemini_api",
            GOOGLE_CLOUD_PROJECT="",
            GEMINI_API_KEY="test-gemini-key",
            GROQ_API_KEY="test-groq-key",
        )

    def test_only_transient_provider_errors_use_a_backup(self) -> None:
        self.assertEqual(
            llm_service._fallback_provider(
                "gemini_api", self.settings, ProviderUnavailable("busy")
            ),
            "groq",
        )
        self.assertIsNone(
            llm_service._fallback_provider(
                "gemini_api", self.settings, ValueError("invalid request")
            )
        )
        self.assertIsNone(
            llm_service._fallback_provider(
                "gemini_api",
                replace(self.settings, GROQ_API_KEY=""),
                ProviderUnavailable("busy"),
            )
        )

    async def test_resume_parsing_falls_back_from_gemini_503_to_groq(self) -> None:
        blueprint_json = (
            '{"candidate_name":"Test Candidate","target_role":"Backend Engineer",'
            '"summary":"Backend engineer.","claimed_projects":[],"tech_stack":["Python"],'
            '"weak_spots":[],"targeted_probes":["Describe a system you designed."]}'
        )
        groq_client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(
                    create=AsyncMock(
                        return_value=SimpleNamespace(
                            choices=[
                                SimpleNamespace(
                                    message=SimpleNamespace(content=blueprint_json)
                                )
                            ]
                        )
                    )
                )
            )
        )

        with (
            patch.object(llm_service, "get_settings", return_value=self.settings),
            patch.object(
                llm_service, "resolve_llm_provider", return_value="gemini_api"
            ),
            patch.object(
                llm_service,
                "_get_client",
                side_effect=ProviderUnavailable("503 UNAVAILABLE"),
            ),
            patch.object(llm_service, "_extract_pdf_text", return_value="resume text"),
            patch.object(llm_service, "_get_groq_client", return_value=groq_client),
        ):
            result = await llm_service.parse_resume_pdf(
                b"%PDF-1.7 test", "Backend Engineer", "standard"
            )

        self.assertEqual(result.candidate_name, "Test Candidate")
        groq_client.chat.completions.create.assert_awaited_once()

    async def test_stream_falls_back_only_before_emitting_a_sentence(self) -> None:
        attempted_providers = []

        async def failover_stream(_session, *, provider: str, **_kwargs):
            attempted_providers.append(provider)
            if provider == "gemini_api":
                raise ProviderUnavailable("503 UNAVAILABLE")
            yield {"text": "Backup response", "emotion": "neutral", "pose": "idle"}

        with (
            patch.object(llm_service, "get_settings", return_value=self.settings),
            patch.object(
                llm_service, "resolve_llm_provider", return_value="gemini_api"
            ),
            patch.object(
                llm_service,
                "_stream_interview_turn_with_provider",
                new=failover_stream,
            ),
        ):
            output = [
                sentence
                async for sentence in llm_service.stream_interview_turn(
                    _session(), is_greeting=True
                )
            ]

        self.assertEqual(output[0]["text"], "Backup response")
        self.assertEqual(attempted_providers, ["gemini_api", "groq"])

    async def test_stream_does_not_duplicate_a_partially_emitted_turn(self) -> None:
        attempted_providers = []

        async def partial_stream(_session, *, provider: str, **_kwargs):
            attempted_providers.append(provider)
            yield {"text": "Partial response", "emotion": "neutral", "pose": "idle"}
            raise ProviderUnavailable("503 UNAVAILABLE")

        with (
            patch.object(llm_service, "get_settings", return_value=self.settings),
            patch.object(
                llm_service, "resolve_llm_provider", return_value="gemini_api"
            ),
            patch.object(
                llm_service,
                "_stream_interview_turn_with_provider",
                new=partial_stream,
            ),
        ):
            output = []
            with self.assertRaises(ProviderUnavailable):
                async for sentence in llm_service.stream_interview_turn(
                    _session(), is_greeting=True
                ):
                    output.append(sentence)

        self.assertEqual(len(output), 1)
        self.assertEqual(attempted_providers, ["gemini_api"])

    async def test_evaluation_falls_back_to_groq(self) -> None:
        scorecard = ScorecardResponse(
            overall_score=80,
            hiring_signal="Hire",
            rubric={
                "technical_depth": 80,
                "communication": 80,
                "problem_solving": 80,
                "resume_alignment": 80,
            },
            strengths=["Clear explanations."],
            red_flags=[],
            question_breakdown=[],
        )
        evaluate = AsyncMock(
            side_effect=[ProviderUnavailable("503 UNAVAILABLE"), scorecard]
        )

        with (
            patch.object(llm_service, "get_settings", return_value=self.settings),
            patch.object(
                llm_service, "resolve_llm_provider", return_value="gemini_api"
            ),
            patch.object(
                llm_service,
                "_evaluate_interview_with_provider",
                evaluate,
            ),
        ):
            result = await llm_service.evaluate_interview(_session())

        self.assertEqual(result.overall_score, 80)
        self.assertEqual(
            [call.args[1] for call in evaluate.await_args_list],
            ["gemini_api", "groq"],
        )


if __name__ == "__main__":
    unittest.main()
