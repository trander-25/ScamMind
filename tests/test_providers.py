import asyncio

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from scammind_contracts import ModelConfiguration, ModelRequest
from scammind_llm_providers import FakeLLMProvider, FakeResponseExhausted, LLMProvider


class FixtureOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: int = Field(strict=True)


async def consume(provider: LLMProvider, request: ModelRequest) -> FixtureOutput:
    return await provider.generate_structured(request, FixtureOutput)


@pytest.mark.asyncio
async def test_fake_fifo_identity_and_exhaustion(model_request: ModelRequest) -> None:
    provider = FakeLLMProvider(["first", "second"])
    first = await provider.generate(model_request)
    second = await provider.generate(model_request)
    assert (first.content, second.content) == ("first", "second")
    assert first.request_id == model_request.request_id
    assert first.provider_id == "fake"
    assert first.model_id == model_request.configuration.model_id
    with pytest.raises(FakeResponseExhausted):
        await provider.generate(model_request)
    assert provider.requests == (model_request, model_request)


@pytest.mark.asyncio
async def test_structured_output_via_dependency_injection(model_request: ModelRequest) -> None:
    assert await consume(FakeLLMProvider(['{"value":3}']), model_request) == FixtureOutput(value=3)


@pytest.mark.parametrize("response", ["not json", "{}", '{"value":"3"}', '{"value":3,"extra":1}'])
@pytest.mark.asyncio
async def test_invalid_structured_output_raises_and_consumes_response(
    model_request: ModelRequest, response: str
) -> None:
    provider = FakeLLMProvider([response])
    with pytest.raises(ValidationError):
        await provider.generate_structured(model_request, FixtureOutput)
    assert provider.requests == (model_request,)
    with pytest.raises(FakeResponseExhausted):
        await provider.generate(model_request)


@pytest.mark.asyncio
async def test_provider_mismatch_does_not_consume_fixture(model_request: ModelRequest) -> None:
    provider = FakeLLMProvider(["one"])
    mismatched = ModelRequest(
        request_id=model_request.request_id,
        messages=model_request.messages,
        configuration=ModelConfiguration(provider_id="other", model_id="fixture-model"),
    )
    with pytest.raises(ValueError, match="provider_id"):
        await provider.generate(mismatched)
    assert provider.requests == ()
    assert (await provider.generate(model_request)).content == "one"


@pytest.mark.asyncio
async def test_concurrent_dispatch_does_not_duplicate_responses(
    model_request: ModelRequest,
) -> None:
    provider = FakeLLMProvider(["one", "two"])
    responses = await asyncio.gather(
        provider.generate(model_request), provider.generate(model_request)
    )
    assert sorted(response.content for response in responses) == ["one", "two"]
    assert len(provider.requests) == 2
