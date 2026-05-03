from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential_jitter,
    retry_if_exception,
)


def _is_fb_rate_limit(exc: BaseException) -> bool:
    try:
        from facebook_business.exceptions import FacebookRequestError
        if not isinstance(exc, FacebookRequestError):
            return False
        body = exc.body() if callable(exc.body) else {}
        code = body.get("error", {}).get("code", 0)
        return code in (4, 17, 32, 613)
    except ImportError:
        return False


def _is_google_quota(exc: BaseException) -> bool:
    try:
        from google.ads.googleads.errors import GoogleAdsException
        if not isinstance(exc, GoogleAdsException):
            return False
        for e in exc.failure.errors:
            if "RESOURCE_EXHAUSTED" in str(e.error_code):
                return True
        return False
    except ImportError:
        return False


fb_retry = retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential_jitter(initial=2, max=60),
    retry=retry_if_exception(_is_fb_rate_limit),
    reraise=True,
)

google_retry = retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential_jitter(initial=2, max=60),
    retry=retry_if_exception(_is_google_quota),
    reraise=True,
)
