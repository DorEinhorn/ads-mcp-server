from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError


def handle_fb_error(exc: Exception) -> None:
    try:
        from facebook_business.exceptions import FacebookRequestError
        if isinstance(exc, FacebookRequestError):
            body = exc.body() if callable(exc.body) else {}
            error = body.get("error", {})
            code = error.get("code", "unknown")
            msg = error.get("message", str(exc))
            user_title = error.get("error_user_title", "")
            detail = f" — {user_title}" if user_title else ""
            raise ToolError(f"Facebook API error {code}: {msg}{detail}") from exc
    except ImportError:
        pass
    raise ToolError(f"Facebook error: {exc}") from exc


def handle_google_error(exc: Exception) -> None:
    try:
        from google.ads.googleads.errors import GoogleAdsException
        if isinstance(exc, GoogleAdsException):
            errors = []
            for error in exc.failure.errors:
                loc = ""
                if error.location and error.location.field_path_elements:
                    loc = f" at '{error.location.field_path_elements}'"
                errors.append(f"[{error.error_code}] {error.message}{loc}")
            raise ToolError(
                f"Google Ads API error (request_id={exc.request_id}): "
                + "; ".join(errors)
            ) from exc
    except ImportError:
        pass
    raise ToolError(f"Google Ads error: {exc}") from exc
