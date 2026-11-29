import pytest
from scammind_contracts import ConversationMessage, ModelConfiguration, ModelRequest


@pytest.fixture
def configuration() -> ModelConfiguration:
    return ModelConfiguration(provider_id="fake", model_id="fixture-model")


@pytest.fixture
def model_request(configuration: ModelConfiguration) -> ModelRequest:
    return ModelRequest(
        request_id="req-1",
        messages=(ConversationMessage(message_id="m1", role="user", content="Xin chào"),),
        configuration=configuration,
    )
