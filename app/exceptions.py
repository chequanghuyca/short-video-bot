class ShortVideoBotError(Exception):
    """Base class for expected application errors."""


class SourceValidationError(ShortVideoBotError):
    """A source URL or payload is not safe to process."""


class SourceFetchError(ShortVideoBotError):
    """A source could not be downloaded or extracted."""


class OpenRouterConfigurationError(ShortVideoBotError):
    """OpenRouter is not configured."""


class OpenRouterError(ShortVideoBotError):
    """OpenRouter returned an unusable response."""


class OpenRouterRateLimitError(OpenRouterError):
    """OpenRouter or its provider rejected a request due to rate limits."""


class PipelineError(ShortVideoBotError):
    """The prompt generation pipeline could not finish."""
