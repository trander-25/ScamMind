import json
from pathlib import Path

import pytest
from pydantic import ValidationError
from scam_alignment_reproduction.backends import RegexTokenizer, SuppliedFeatures
from scam_alignment_reproduction.cli import PACKAGE, load_config
from scam_alignment_reproduction.hints import make_hint
from scam_alignment_reproduction.ingestion import from_shared, parse_timestamp, read_lovefraud
from scam_alignment_reproduction.pipeline import analyze
from scam_alignment_reproduction.preprocessing import before_request, build_rounds
from scam_alignment_reproduction.schemas import (
    AnalysisResult,
    Conversation,
    FinancialRequestAnnotation,
    Message,
    StudyTrial,
)
from scammind_contracts import Conversation as SharedConversation
from scammind_contracts import ConversationMessage


def test_native_reader_merge_evidence_and_encoding(tmp_path: Path) -> None:
    p = tmp_path / "synthetic.txt"
    p.write_bytes(
        "Speaker One\nHello\n\nSpeaker One\nagain\n\nSpeaker Two\nCafé\n".encode("cp1252")
    )
    c = read_lovefraud(p, "synthetic", {"Speaker One": "A", "Speaker Two": "B"}, encoding="cp1252")
    r = build_rounds(c)
    assert r[0].a.text == "Hello\nagain"
    assert r[0].a.source_ids == ("line-1", "line-4")
    assert r[0].b.text == "Café"
    assert c.source_sha256
    with pytest.raises(ValueError, match="unmapped"):
        read_lovefraud(p, "synthetic", {"unknown": "A", "Speaker Two": "B"}, encoding="cp1252")


def test_manual_boundary_cut_before_merge_and_explicit_orphan_policy() -> None:
    messages = tuple(
        Message(message_id=str(i), speaker="A" if i % 2 == 0 else "B", text=str(i))
        for i in range(82)
    )
    c = Conversation(conversation_id="synthetic", source_sha256="a" * 64, messages=messages)
    annotation = FinancialRequestAnnotation(
        conversation_id="synthetic",
        source_sha256="a" * 64,
        annotator_id="synthetic-reviewer",
        status="verified_financial_request",
        request_message_id="81",
        requesting_speaker="B",
    )
    with pytest.raises(ValueError, match="unpaired"):
        before_request(c, annotation)
    rounds = before_request(c, annotation, edge_policy="drop_unpaired_edges")
    assert len(rounds) == 40
    assert rounds[-1].b.message_id == "79"
    assert all("81" not in (r.a.source_ids + r.b.source_ids) for r in rounds)
    # Same speaker request must not merge into its earlier response.
    same = c.model_copy(
        update={
            "messages": messages[:80]
            + (Message(message_id="request", speaker="B", text="synthetic boundary"),)
        }
    )
    ann = annotation.model_copy(update={"request_message_id": "request"})
    assert before_request(same, ann)[-1].b.text == "79"
    with pytest.raises(ValueError, match="checksum"):
        before_request(c, annotation.model_copy(update={"source_sha256": "b" * 64}))


def test_alternation_and_schema_reject_invalid_states() -> None:
    with pytest.raises(ValidationError):
        Conversation(
            conversation_id="x",
            context="NONE",
            messages=(Message(message_id="a", speaker="A", text="a"),),
        )
    with pytest.raises(ValidationError):
        FinancialRequestAnnotation(
            conversation_id="x",
            source_sha256="a" * 64,
            annotator_id="test",
            status="verified_financial_request",
        )
    with pytest.raises(ValidationError):
        Message(message_id="x", speaker="A", text=" ")
    with pytest.raises(ValueError):
        build_rounds(
            Conversation(
                conversation_id="x",
                messages=(
                    Message(message_id="1", speaker="B", text="b"),
                    Message(message_id="2", speaker="A", text="a"),
                ),
            )
        )
    with pytest.raises(ValidationError):
        StudyTrial.model_validate(
            {
                "participant_id": "p",
                "dialogue_id": "d",
                "condition": 0,
                "truth_scam": True,
                "judged_scam": True,
                "final_round": 1,
                "confidence": [{"round_index": 2, "rating": 11}],
            }
        )


def test_shared_adapter_requires_roles_and_explicit_timezone() -> None:
    c = SharedConversation(
        conversation_id="shared",
        messages=(ConversationMessage(message_id="m", role="system", content="synthetic"),),
    )
    with pytest.raises(ValueError, match="mapping"):
        from_shared(c, {"user": "A", "assistant": "B"})
    with pytest.raises(ValueError, match="timezone"):
        parse_timestamp("2026-11-28 12:00", "%Y-%m-%d %H:%M")
    assert parse_timestamp("2026-11-28 12:00", "%Y-%m-%d %H:%M", "UTC").utcoffset() is not None


def test_pipeline_prefix_causality_hints_and_roundtrip() -> None:
    fixture = json.loads((PACKAGE / "examples/synthetic.json").read_text(encoding="utf-8"))
    c = Conversation.model_validate(fixture["conversation"])
    config = load_config(PACKAGE / "configs/offline.yaml")
    backend = SuppliedFeatures(fixture["features"])
    result = analyze(c, config, RegexTokenizer(), backend, backend)
    assert result.analyzed_rounds == 5 and len(result.patterns) == 1
    prefix = c.model_copy(update={"messages": c.messages[:4]})
    partial = analyze(prefix, config, RegexTokenizer(), backend, backend)
    for full, earlier in zip(result.trajectories, partial.trajectories, strict=True):
        assert full.scores[:2] == earlier.scores
    assert AnalysisResult.model_validate_json(result.model_dump_json()) == result
    rounds = build_rounds(c)
    assert make_hint(result, rounds, 0).text == ""
    assert make_hint(result, rounds, 1).displayed_levels == ()
    assert make_hint(result, rounds, 1).keyword_matches == ("project",)
    assert make_hint(result, rounds, 2).displayed_levels == ("lexical", "syntactic")
    assert not make_hint(result, rounds, 2).patterns  # No hidden high-level leakage into ablation.
    assert make_hint(result, rounds, 3).displayed_levels == ("semantic", "situation")
    assert len(make_hint(result, rounds, 4).patterns) == 1
    with pytest.raises(ValueError, match="prefix"):
        make_hint(result, rounds[:-1], 4)
    changed = rounds[0].model_copy(
        update={"a": rounds[0].a.model_copy(update={"text": "changed keyword content"})}
    )
    with pytest.raises(ValueError, match="content"):
        make_hint(result, (changed,) + rounds[1:], 1)
    fake = rounds[0].model_copy(update={"a": rounds[0].a.model_copy(update={"text": "fabricated"})})
    with pytest.raises(ValueError, match="text differs"):
        analyze(c, config, RegexTokenizer(), backend, backend, rounds=(fake,))


def test_no_context_does_not_call_features() -> None:
    c = Conversation(conversation_id="none", context="NONE")
    config = load_config(PACKAGE / "configs/offline.yaml")
    backend = SuppliedFeatures({})
    result = analyze(c, config, RegexTokenizer(), backend, backend)
    assert result.analyzed_rounds == 0
    assert all(not t.scores for t in result.trajectories)
    assert result.missing_information
    assert not make_hint(result, (), 4).patterns
