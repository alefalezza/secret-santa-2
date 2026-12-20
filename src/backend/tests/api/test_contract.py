"""The application exposes exactly the paths, methods and status codes of the contract (http-api).

The routers are written by hand: this test takes the place of the guarantee that generated
routers would give. Request and response bodies are checked by the generated models.
"""

from pathlib import Path

import yaml

from app.main import app

# Mounted read-only by docker-compose.yml
CONTRACT = Path("/api/openapi.yaml")
HTTP_METHODS = {"get", "post", "put", "patch", "delete"}

Operations = dict[tuple[str, str], set[str]]


def status_codes_by_operation(paths: dict) -> Operations:
    """(path, method) -> status codes, from the `paths` of an OpenAPI document."""
    return {
        (path, method.upper()): set(operation["responses"])
        for path, operations in paths.items()
        for method, operation in operations.items()
        if method in HTTP_METHODS
    }


def test_app_has_the_operations_and_status_codes_of_the_contract_when_validation_errors_are_ignored():
    contract = yaml.safe_load(CONTRACT.read_text())
    expected = status_codes_by_operation(contract["paths"])

    # FastAPI adds 422 (invalid request) by itself: the contract does not list it
    actual = {
        operation: codes - {"422"}
        for operation, codes in status_codes_by_operation(app.openapi()["paths"]).items()
    }

    assert actual == expected
