"""AURIX Python SDK Exception Hierarchy."""

class AurixError(Exception):
    """Base exception for all AURIX SDK errors."""
    def __init__(self, message: str, status_code: int = 500, error_code: str = "api_error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code

    def __str__(self) -> str:
        return f"[{self.error_code} - HTTP {self.status_code}] {self.message}"


class AuthenticationError(AurixError):
    """Raised when the provided API key is invalid, revoked, or missing."""
    def __init__(self, message: str = "Invalid or revoked API key."):
        super().__init__(message, status_code=401, error_code="authentication_error")


class RateLimitError(AurixError):
    """Raised when the caller exceeds their configured RPM quota."""
    def __init__(self, message: str = "Rate limit exceeded.", retry_after: int = 60):
        super().__init__(message, status_code=429, error_code="rate_limit_error")
        self.retry_after = retry_after


class InvalidRequestError(AurixError):
    """Raised when request payload fails schema validation or model does not exist."""
    def __init__(self, message: str = "Invalid request payload.", status_code: int = 400):
        super().__init__(message, status_code=status_code, error_code="invalid_request_error")


class APIConnectionError(AurixError):
    """Raised when the SDK cannot establish connection to the AURIX gateway."""
    def __init__(self, message: str = "Failed to connect to AURIX API server."):
        super().__init__(message, status_code=503, error_code="connection_error")
