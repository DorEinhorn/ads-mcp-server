from mcp.server.fastmcp.exceptions import ToolError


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
