"""Package source allowlist, excluding secrets, user data and upstream assets."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = ("apps", "pipelines", "packages", "scripts", "docs", "tests", "configs", "infra")
FILES = (
    "README.md",
    "AGENTS.md",
    "PLANS.md",
    "THIRD_PARTY_NOTICES.md",
    "pyproject.toml",
    "uv.lock",
    ".python-version",
    ".env.example",
    ".gitignore",
    "eslint.config.mjs",
    "evaluation/fixtures/product_latency_cases.json",
    "evaluation/fixtures/product_holdout_cases.json",
    "design-reference/momo-techday-2026/DESIGN.md",
    "design-reference/momo-techday-2026/animations.md",
    "design-reference/momo-techday-2026/ASSET_LICENSES.md",
    "design-reference/momo-techday-2026/design-tokens.json",
)
EXTENSIONS = {
    ".py",
    ".toml",
    ".md",
    ".yaml",
    ".json",
    ".html",
    ".css",
    ".js",
    ".cjs",
    ".mjs",
    ".lock",
    ".typed",
    ".ps1",
    ".service",
}


def main() -> None:
    selected = {ROOT / name for name in FILES}
    selected.update(
        path
        for path in (ROOT / "apps/web/media").iterdir()
        if path.is_file() and path.suffix in {".svg", ".webp", ".woff2", ".txt"}
    )
    for name in DIRECTORIES:
        selected.update(
            path
            for path in (ROOT / name).rglob("*")
            if path.is_file()
            and (path.suffix in EXTENSIONS or path.name == "Caddyfile")
            and not set(path.parts) & {"__pycache__", "node_modules", ".venv", "dist"}
        )
    for paper in (ROOT / "research/papers").iterdir():
        if (paper / "pyproject.toml").exists():
            selected.add(paper / "pyproject.toml")
            if (paper / "README.md").exists():
                selected.add(paper / "README.md")
            selected.update(
                path
                for path in (paper / "src").rglob("*")
                if path.is_file() and path.suffix in EXTENSIONS and "__pycache__" not in path.parts
            )
    target = ROOT / "local/scammind-submission.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for path in sorted(selected):
            if path.exists():
                archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(target) as archive:
        assert not any(
            "/upstream/" in name or name.endswith("/.env") or name == ".env"
            for name in archive.namelist()
        )
        print(f"Packaged {len(archive.namelist())} source files into {target.name}")


if __name__ == "__main__":
    main()
