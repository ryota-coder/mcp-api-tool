from typing import TypedDict

from mcp.server import MCPServer

ALLOWED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}

mcp = MCPServer("api-tool")


class ValidationResult(TypedDict):
    valid: bool
    method: str
    path: str
    errors: list[str]


@mcp.tool()
def validate_api_endpoint(method: str, path: str) -> ValidationResult:
    """Check whether an HTTP method and path are in a valid format.

    The method must be one of GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS (uppercase).
    The path must start with "/" and must not contain whitespace.
    Returns the reasons for any failure in "errors" (empty when valid).
    """
    errors: list[str] = []
    if method not in ALLOWED_METHODS:
        if method.upper() in ALLOWED_METHODS:
            errors.append(f'method must be uppercase: use "{method.upper()}" instead of "{method}"')
        else:
            allowed = ", ".join(sorted(ALLOWED_METHODS))
            errors.append(f'unknown method "{method}": must be one of {allowed}')
    if not path.startswith("/"):
        errors.append('path must start with "/"')
    if any(c.isspace() for c in path):
        errors.append("path must not contain whitespace")
    return {"valid": not errors, "method": method, "path": path, "errors": errors}


if __name__ == "__main__":
    mcp.run()
