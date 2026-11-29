import asyncio
import json
from pathlib import Path

import pytest
from case_reproduction.composition import OfflineFixture, OfflineRuntime, build_offline
from case_reproduction.conversational_agent import (
    ConversationalAgent,
    DecisionLogic,
    Generator,
    SafetyFilter,
)
from case_reproduction.information_extractor import InformationExtractor
from case_reproduction.pipeline import CasePipeline
from case_reproduction.prompts import PromptLibrary
from case_reproduction.schemas import SafetyAssessment, SafetyVerdict, TerminationReason
from scammind_contracts import Conversation
from scammind_llm_providers import FakeLLMProvider


@pytest.mark.asyncio
async def test_offline_interview_to_deferred_validated_intelligence(
    runtime: OfflineRuntime, fixture: OfflineFixture
) -> None:
    await runtime.agent.start(fixture.session_id, data_origin="synthetic_fixture")
    for text in fixture.user_inputs:
        decision = await runtime.agent.submit(fixture.session_id, text)
    assert decision.ended
    transcript = await runtime.store.get_transcript(fixture.session_id)
    assert len(transcript.conversation.messages) == 4
    assert all("<CASE_END>" not in item.content for item in transcript.conversation.messages)
    assert runtime.extractor_provider.requests == ()
    assert len(await runtime.store.pending_transcripts(8)) == 1
    outcomes = await runtime.pipeline.process_pending()
    assert outcomes[0].status == "processed"
    record = await runtime.store.get_intelligence(fixture.session_id)
    assert record.intelligence == fixture.extractor_responses[0]
    assert record.extraction_origin == "fake_scripted"
    assert await runtime.pipeline.process_pending() == ()
    generator_payload = runtime.generator_provider.requests[-1].messages[-1].content
    assert len(json.loads(generator_payload)["conversation"]) == 3
    assert "session_id" not in generator_payload
    with pytest.raises(ValueError, match="ended"):
        await runtime.agent.submit(fixture.session_id, "more text")


@pytest.mark.asyncio
async def test_explicit_stop_skips_llms_and_persists_transcript(runtime: OfflineRuntime) -> None:
    await runtime.agent.start("stop", data_origin="synthetic_fixture")
    decision = await runtime.agent.submit("stop", "Please stop.", stop_requested=True)
    assert decision.termination_reason == TerminationReason.USER_STOP
    assert runtime.generator_provider.requests == runtime.safety_provider.requests == ()
    assert (await runtime.store.get_transcript("stop")).conversation.messages[
        0
    ].content == "Please stop."


@pytest.mark.asyncio
async def test_generator_failure_is_visible_and_fails_closed(
    paper_root: Path, fixture: OfflineFixture
) -> None:
    broken = OfflineFixture.model_validate({**fixture.model_dump(), "generator_responses": []})
    runtime = build_offline(paper_root / "configs/offline.yaml", broken)
    await runtime.agent.start("error", data_origin="synthetic_fixture")
    decision = await runtime.agent.submit("error", "Synthetic report")
    assert decision.branch == "component_error" and decision.ended
    assert runtime.store.failures[0].error_type == "FakeResponseExhausted"
    assert runtime.store.failures[0].stage == "conversation"


@pytest.mark.asyncio
async def test_parallel_input_dispatch(runtime: OfflineRuntime) -> None:
    generator_started, safety_started = asyncio.Event(), asyncio.Event()

    class GeneratorProbe:
        async def generate(self, conversation: Conversation) -> str:
            generator_started.set()
            await safety_started.wait()
            return "Which surface was involved?"

    class SafetyProbe:
        async def assess(self, conversation: Conversation) -> SafetyAssessment:
            safety_started.set()
            await generator_started.wait()
            return SafetyAssessment(verdict=SafetyVerdict.SAFE)

    agent = ConversationalAgent(
        GeneratorProbe(), SafetyProbe(), DecisionLogic(runtime.configuration.session), runtime.store
    )
    await agent.start("parallel", data_origin="synthetic_fixture")
    result = await asyncio.wait_for(agent.submit("parallel", "A synthetic report"), timeout=1)
    assert result.branch == "generated"


@pytest.mark.asyncio
async def test_invalid_safety_result_never_exposes_generator(
    runtime: OfflineRuntime, paper_root: Path
) -> None:
    prompts = PromptLibrary(paper_root / "prompts/manifest.yaml", "0.1.0")
    agent = ConversationalAgent(
        Generator(
            FakeLLMProvider(["This generated content must not be shown"]),
            runtime.configuration.models.generator,
            prompts,
            runtime.configuration.session.termination_token,
        ),
        SafetyFilter(
            FakeLLMProvider(['{"verdict":"UNKNOWN"}']),
            runtime.configuration.models.safety_filter,
            prompts,
        ),
        DecisionLogic(runtime.configuration.session),
        runtime.store,
    )
    await agent.start("safety-error", data_origin="synthetic_fixture")
    decision = await agent.submit("safety-error", "Synthetic report")
    assert decision.branch == "component_error" and decision.ended
    transcript = await runtime.store.get_transcript("safety-error")
    assert "must not be shown" not in transcript.model_dump_json()
    assert runtime.store.failures[0].error_type == "ValidationError"


@pytest.mark.asyncio
async def test_extraction_failure_isolated_and_pending_until_explicit_retry(
    runtime: OfflineRuntime, fixture: OfflineFixture, paper_root: Path
) -> None:
    for session_id in ("invalid", "valid"):
        await runtime.agent.start(session_id, data_origin="synthetic_fixture")
        await runtime.agent.submit(session_id, "Synthetic report", stop_requested=True)
    prompts = PromptLibrary(paper_root / "prompts/manifest.yaml", "0.1.0")

    def batch(responses: list[str]) -> CasePipeline:
        extractor = InformationExtractor(
            FakeLLMProvider(responses),
            runtime.configuration.models.information_extractor,
            prompts,
            paper_root / "prompts/examples/extraction.json",
        )
        return CasePipeline(
            runtime.store, extractor, runtime.store, batch_size=8, extraction_origin="fake_scripted"
        )

    valid_json = fixture.extractor_responses[0].model_dump_json()
    outcomes = await batch(["{}", valid_json]).process_pending()
    assert [item.status for item in outcomes] == ["failed", "processed"]
    assert runtime.store.failures[0].error_type == "ValidationError"
    assert [
        item.conversation.conversation_id for item in await runtime.store.pending_transcripts(8)
    ] == ["invalid"]
    assert (await batch([valid_json]).process_pending())[0].status == "processed"
    assert await runtime.store.pending_transcripts(8) == ()
