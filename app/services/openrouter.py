import asyncio
import json
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import Any, Generic, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from app.config import Settings
from app.exceptions import (
    OpenRouterConfigurationError,
    OpenRouterError,
    OpenRouterRateLimitError,
)
from app.models import GenerationUsage

OutputT = TypeVar("OutputT", bound=BaseModel)


@dataclass(frozen=True)
class ValidatedToolResult(Generic[OutputT]):
    value: OutputT
    generation_id: str | None
    usage: GenerationUsage


class OpenRouterClient:
    def __init__(
        self,
        settings: Settings,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings = settings
        self._owns_client = client is None
        self.client = client or httpx.AsyncClient(
            timeout=httpx.Timeout(settings.llm_timeout_seconds),
            trust_env=False,
            headers={"Content-Type": "application/json"},
        )

    async def close(self) -> None:
        if self._owns_client:
            await self.client.aclose()

    async def call_validated_tool(
        self,
        *,
        messages: list[dict[str, str]],
        tool_name: str,
        tool_description: str,
        output_model: type[OutputT],
        temperature: float,
        max_tokens: int,
        api_key: str | None = None,
    ) -> ValidatedToolResult[OutputT]:
        resolved_api_key = self._resolve_api_key(api_key)

        request_messages = list(messages)
        last_error: Exception | None = None
        for validation_attempt in range(2):
            body = {
                "model": self.settings.openrouter_model,
                "messages": request_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "tools": [
                    {
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "description": tool_description,
                            "parameters": output_model.model_json_schema(),
                        },
                    }
                ],
                "tool_choice": {"type": "function", "function": {"name": tool_name}},
                "provider": {"require_parameters": True},
            }
            payload = await self._post_with_retry(body, resolved_api_key)
            try:
                arguments = self._extract_tool_arguments(payload, tool_name)
                value = output_model.model_validate(arguments)
                return ValidatedToolResult(
                    value=value,
                    generation_id=payload.get("id"),
                    usage=self._parse_usage(payload.get("usage", {})),
                )
            except (
                json.JSONDecodeError,
                KeyError,
                TypeError,
                ValidationError,
                OpenRouterError,
            ) as exc:
                last_error = exc
                if validation_attempt == 0:
                    request_messages = request_messages + [
                        {
                            "role": "user",
                            "content": (
                                "Phản hồi trước không khớp function schema. Hãy tạo lại toàn bộ "
                                f"arguments cho tool {tool_name}; không thêm field ngoài schema. "
                                f"Lỗi validation: {str(exc)[:800]}"
                            ),
                        }
                    ]
                    continue

        raise OpenRouterError(f"Output của model không hợp lệ sau repair retry: {last_error}")

    def _resolve_api_key(self, provided_api_key: str | None) -> str:
        if provided_api_key and provided_api_key.strip():
            return provided_api_key.strip()
        if self.settings.openrouter_configured:
            return self.settings.openrouter_api_key.get_secret_value()  # type: ignore[union-attr]
        raise OpenRouterConfigurationError(
            "Hãy nhập OpenRouter API key trên giao diện hoặc cấu hình OPENROUTER_API_KEY"
        )

    async def _post_with_retry(self, body: dict[str, Any], api_key: str) -> dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": self.settings.openrouter_app_url,
            "X-OpenRouter-Title": self.settings.openrouter_app_name,
        }
        last_status: int | None = None
        last_message = ""

        for attempt in range(3):
            try:
                response = await self.client.post(
                    f"{self.settings.openrouter_base_url.rstrip('/')}/chat/completions",
                    headers=headers,
                    json=body,
                )
            except httpx.TimeoutException as exc:
                if attempt == 2:
                    raise OpenRouterError("OpenRouter request hết thời gian") from exc
                await asyncio.sleep(2**attempt)
                continue
            except httpx.HTTPError as exc:
                if attempt == 2:
                    raise OpenRouterError(f"Không kết nối được OpenRouter: {exc}") from exc
                await asyncio.sleep(2**attempt)
                continue

            last_status = response.status_code
            if response.status_code < 400:
                try:
                    data = response.json()
                except json.JSONDecodeError as exc:
                    raise OpenRouterError("OpenRouter trả JSON không hợp lệ") from exc
                if not isinstance(data, dict):
                    raise OpenRouterError("OpenRouter trả response không đúng object schema")
                return data

            last_message = self._safe_error_message(response)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < 2:
                    await asyncio.sleep(self._retry_delay(response, attempt))
                    continue
                if response.status_code == 429:
                    raise OpenRouterRateLimitError(
                        f"OpenRouter rate limit sau retry: {last_message}"
                    )
            raise OpenRouterError(f"OpenRouter trả HTTP {response.status_code}: {last_message}")

        if last_status == 429:
            raise OpenRouterRateLimitError(f"OpenRouter rate limit: {last_message}")
        raise OpenRouterError(f"OpenRouter request thất bại: HTTP {last_status}")

    @staticmethod
    def _extract_tool_arguments(payload: dict[str, Any], tool_name: str) -> dict[str, Any]:
        try:
            message = payload["choices"][0]["message"]
        except (KeyError, IndexError, TypeError) as exc:
            raise OpenRouterError("Response thiếu choices[0].message") from exc

        tool_calls = message.get("tool_calls") or []
        for tool_call in tool_calls:
            function = tool_call.get("function", {})
            if function.get("name") == tool_name:
                arguments = function.get("arguments")
                if isinstance(arguments, str):
                    decoded = json.loads(arguments)
                else:
                    decoded = arguments
                if not isinstance(decoded, dict):
                    raise OpenRouterError("Tool arguments phải là JSON object")
                return decoded

        content = message.get("content")
        if isinstance(content, str) and content.strip():
            cleaned = content.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.removeprefix("```json").removeprefix("```")
                cleaned = cleaned.removesuffix("```").strip()
            decoded = json.loads(cleaned)
            if isinstance(decoded, dict):
                return decoded

        raise OpenRouterError(f"Response không gọi tool bắt buộc: {tool_name}")

    @staticmethod
    def _parse_usage(raw: object) -> GenerationUsage:
        if not isinstance(raw, dict):
            return GenerationUsage()
        cost = raw.get("cost")
        return GenerationUsage(
            prompt_tokens=max(int(raw.get("prompt_tokens") or 0), 0),
            completion_tokens=max(int(raw.get("completion_tokens") or 0), 0),
            total_tokens=max(int(raw.get("total_tokens") or 0), 0),
            cost=float(cost) if cost is not None else None,
        )

    @staticmethod
    def _safe_error_message(response: httpx.Response) -> str:
        try:
            data = response.json()
            if isinstance(data, dict):
                error = data.get("error")
                if isinstance(error, dict):
                    return str(error.get("message") or "unknown error")[:1_000]
        except json.JSONDecodeError:
            pass
        return response.text[:1_000] or "unknown error"

    @staticmethod
    def _retry_delay(response: httpx.Response, attempt: int) -> float:
        retry_after = response.headers.get("retry-after")
        if retry_after:
            try:
                return min(max(float(retry_after), 0.1), 30.0)
            except ValueError:
                try:
                    target = parsedate_to_datetime(retry_after)
                    delay = (
                        target.timestamp()
                        - parsedate_to_datetime(
                            response.headers.get("date", retry_after)
                        ).timestamp()
                    )
                    return min(max(delay, 0.1), 30.0)
                except (TypeError, ValueError, OverflowError):
                    pass
        return float(2**attempt)
