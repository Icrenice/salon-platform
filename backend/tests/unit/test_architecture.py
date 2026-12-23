"""UT-16: the layers depend only inwards (technical design §4, design goal OD2).

The test reads the source with ``ast`` instead of importing it, so a forbidden
import is found even in code that is never executed.
"""

import ast
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parents[2] / "app"

FRAMEWORKS = {"fastapi", "starlette", "sqlalchemy", "alembic", "psycopg", "pydantic", "httpx"}

FORBIDDEN = {
    # The domain is pure Python: no frameworks, no other layer of the app.
    "domain": FRAMEWORKS | {"app.api", "app.application", "app.infrastructure"},
    # Use cases know no web framework, database or concrete adapter.
    "application": {
        "fastapi",
        "starlette",
        "sqlalchemy",
        "alembic",
        "psycopg",
        "app.api",
        "app.infrastructure",
    },
}


def imported_modules(source: str, module: str) -> set[str]:
    """Absolute names of every module imported by ``source``.

    ``module`` is the dotted name of the file itself (e.g. ``app.domain.policy``),
    needed to resolve relative imports such as ``from ..infrastructure import x``.
    """
    package = module.split(".")[:-1]
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[: len(package) - (node.level - 1)]
                name = ".".join(base + ([node.module] if node.module else []))
            else:
                name = node.module or ""
            found.add(name)
            # "from .. import api" imports the module app.api, so record each name too.
            found.update(f"{name}.{alias.name}" for alias in node.names)
    return found


def violations(source: str, module: str, forbidden: set[str]) -> set[str]:
    return {
        name
        for name in imported_modules(source, module)
        if any(name == bad or name.startswith(bad + ".") for bad in forbidden)
    }


def layer_files(layer: str) -> list[Path]:
    return sorted((APP_DIR / layer).rglob("*.py"))


def module_name(path: Path) -> str:
    relative = path.relative_to(APP_DIR.parent).with_suffix("")
    return ".".join(relative.parts)


@pytest.mark.parametrize("layer", sorted(FORBIDDEN))
def test_layer_has_no_forbidden_imports(layer: str) -> None:
    files = layer_files(layer)
    assert files, f"no Python files found for layer {layer}"
    problems = {
        module_name(path): found
        for path in files
        if (
            found := violations(
                path.read_text(encoding="utf-8"), module_name(path), FORBIDDEN[layer]
            )
        )
    }
    assert problems == {}


# The checks below prove the detector itself works; otherwise the test above
# could pass simply because it never finds anything.


@pytest.mark.parametrize(
    "source",
    [
        "import fastapi",
        "from sqlalchemy.orm import Session",
        "import pydantic.fields",
        "from app.infrastructure.clock import SystemClock",
        "from ..infrastructure import clock",
        "from .. import api",
    ],
)
def test_detector_finds_forbidden_import(source: str) -> None:
    assert violations(source, "app.domain.rules", FORBIDDEN["domain"])


@pytest.mark.parametrize(
    "source",
    [
        "from datetime import timedelta",
        "from zoneinfo import ZoneInfo",
        "from .policy import BookingPolicy",
        "import fastapi_extra_unrelated_name_is_not_fastapi as x",
    ],
)
def test_detector_allows_clean_import(source: str) -> None:
    assert not violations(source, "app.domain.rules", FORBIDDEN["domain"])


def test_relative_import_is_resolved() -> None:
    found = imported_modules("from ..infrastructure import clock", "app.domain.rules")
    assert {"app.infrastructure", "app.infrastructure.clock"} <= found
