from google.ads.googleads.errors import GoogleAdsException
from google.api_core.exceptions import GoogleAPICallError
from mcp.server.fastmcp.exceptions import ToolError

_GOOGLE_ADS_API_DISABLED_HINT = (
    "Connector configuration issue: the Google Ads API appears to be disabled "
    "for the Google Cloud project that owns GOOGLE_ADS_CLIENT_ID. Enable the "
    "Google Ads API in that project, then redeploy the connector. If you move "
    "to a different OAuth client project, generate a new refresh token for that "
    "client as well."
)

_API_DISABLED_MARKERS = (
    "service_disabled",
    "api has not been used",
    "it is disabled",
    "google ads api has not been used",
    "googleads.googleapis.com",
)


def _format_google_ads_failure(exc: GoogleAdsException) -> str:
    errors = []
    for error in exc.failure.errors:
        loc = ""
        if error.location and error.location.field_path_elements:
            loc = f" at '{error.location.field_path_elements}'"
        errors.append(f"[{error.error_code}] {error.message}{loc}")
    return "; ".join(errors)


def _looks_like_google_ads_api_disabled(exc: Exception) -> bool:
    details = " ".join(
        part
        for part in (
            str(exc),
            repr(exc),
            getattr(exc, "message", ""),
            getattr(exc, "reason", ""),
        )
        if part
    ).lower()
    return any(marker in details for marker in _API_DISABLED_MARKERS)


def handle_google_error(exc: Exception) -> None:
    if isinstance(exc, GoogleAdsException):
        message = _format_google_ads_failure(exc)
        api_disabled = _looks_like_google_ads_api_disabled(
            exc
        ) or _looks_like_google_ads_api_disabled(Exception(message))
        if api_disabled:
            message = f"{message}; {_GOOGLE_ADS_API_DISABLED_HINT}"
        raise ToolError(
            f"Google Ads API error (request_id={exc.request_id}): {message}"
        ) from exc

    if isinstance(exc, GoogleAPICallError):
        if _looks_like_google_ads_api_disabled(exc):
            raise ToolError(_GOOGLE_ADS_API_DISABLED_HINT) from exc

    if _looks_like_google_ads_api_disabled(exc):
        raise ToolError(
            f"{_GOOGLE_ADS_API_DISABLED_HINT} Original error: {exc}"
        ) from exc

    raise ToolError(f"Google Ads error: {exc}") from exc
