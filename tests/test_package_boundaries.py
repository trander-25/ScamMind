"""Enforce imports for the two implemented packages, not hypothetical future modules."""

import ast
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("package", "allowed_imports", "allowed_dependencies"),
    [
        ("contracts", {"pydantic"}, {"pydantic"}),
        (
            "llm_providers",
            {"pydantic", "scammind_contracts"},
            {"pydantic", "scammind-contracts"},
        ),
    ],
)
def test_shared_packages_only_depend_on_neutral_layers(
    package: str, allowed_imports: set[str], allowed_dependencies: set[str]
) -> None:
    base = ROOT / "packages" / package
    manifest = tomllib.loads((base / "pyproject.toml").read_text(encoding="utf-8"))
    for dependency in manifest["project"]["dependencies"]:
        name = dependency.split(">=")[0]
        assert name in allowed_dependencies, f"Unexpected dependency in {package}: {dependency}"
    for source in (base / "src").rglob("*.py"):
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
            imports: list[str] = []
            if isinstance(node, ast.Import):
                imports = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imports = [node.module.split(".")[0]]
            for module in imports:
                assert module in allowed_imports | sys.stdlib_module_names, (
                    f"Forbidden import in {source}: {module}"
                )
