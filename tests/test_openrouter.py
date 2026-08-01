import json

import httpx
import pytest

from app.config import Settings
from app.exceptions import OpenRouterConfigurationError
from app.models import EvidencePackage
from app.services.openrouter import OpenRouterClient
from tests.factories import make_evidence


async def test_parses_and_validates_tool_call() -> None:
    evidence = make_evidence()

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["tool_choice"]["function"]["name"] == "submit_evidence_package"
        assert request.headers["authorization"] == "Bearer test-key"
        return httpx.Response(
            200,
            json={
                "id": "gen_test",
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [
                                {
                                    "type": "function",
                                    "function": {
                                        "name": "submit_evidence_package",
                                        "arguments": json.dumps(
                                            evidence.model_dump(mode="json"), ensure_ascii=False
                                        ),
                                    },
                                }
                            ],
                        }
                    }
                ],
                "usage": {
                    "prompt_tokens": 100,
                    "completion_tokens": 50,
                    "total_tokens": 150,
                    "cost": 0,
                },
            },
            request=request,
        )

    http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = OpenRouterClient(
        Settings(openrouter_api_key="test-key"),
        client=http_client,
    )
    try:
        result = await client.call_validated_tool(
            messages=[{"role": "user", "content": "test"}],
            tool_name="submit_evidence_package",
            tool_description="test",
            output_model=EvidencePackage,
            temperature=0.1,
            max_tokens=1_000,
        )
        assert result.value.claims[0].id == "claim_1"
        assert result.generation_id == "gen_test"
        assert result.usage.total_tokens == 150
    finally:
        await http_client.aclose()


async def test_retries_once_when_tool_arguments_fail_validation() -> None:
    calls = 0
    evidence = make_evidence()

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        arguments = (
            {"topic_summary": "short", "claims": []}
            if calls == 1
            else evidence.model_dump(mode="json")
        )
        return httpx.Response(
            200,
            json={
                "id": f"gen_{calls}",
                "choices": [
                    {
                        "message": {
                            "tool_calls": [
                                {
                                    "function": {
                                        "name": "submit_evidence_package",
                                        "arguments": json.dumps(arguments),
                                    }
                                }
                            ]
                        }
                    }
                ],
            },
            request=request,
        )

    http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = OpenRouterClient(Settings(openrouter_api_key="test-key"), client=http_client)
    try:
        result = await client.call_validated_tool(
            messages=[{"role": "user", "content": "test"}],
            tool_name="submit_evidence_package",
            tool_description="test",
            output_model=EvidencePackage,
            temperature=0.1,
            max_tokens=1_000,
        )
        assert calls == 2
        assert result.value.claims[0].status.value == "supported"
    finally:
        await http_client.aclose()


def test_request_key_overrides_server_key_without_mutating_settings() -> None:
    client = OpenRouterClient(Settings(openrouter_api_key="server-key"))
    try:
        assert client._resolve_api_key(" request-key ") == "request-key"
        assert client._resolve_api_key(None) == "server-key"
    finally:
        import asyncio

        asyncio.run(client.close())


def test_missing_request_and_server_key_is_rejected() -> None:
    client = OpenRouterClient(Settings(openrouter_api_key=""))
    try:
        with pytest.raises(OpenRouterConfigurationError, match="giao diện"):
            client._resolve_api_key(None)
    finally:
        import asyncio

        asyncio.run(client.close())
