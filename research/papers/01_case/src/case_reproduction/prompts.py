"""Versioned prompt assets; untrusted transcript content stays in user-role payloads."""

from pathlib import Path
from string import Template
from typing import Literal

import yaml

from .schemas import CaseModel, NonBlank


class PromptSpec(CaseModel):
    file: NonBlank
    version: NonBlank
    provenance: Literal["EXTENSION", "INFERRED"]
    purpose: NonBlank
    input_variables: tuple[str, ...]
    input_payload: NonBlank
    expected_output: NonBlank
    paper_reference: NonBlank
    design_rationale: NonBlank
    limitations: NonBlank


class PromptManifest(CaseModel):
    prompts: dict[str, PromptSpec]


class PromptLibrary:
    def __init__(self, manifest_path: Path, required_version: str) -> None:
        self._base = manifest_path.resolve().parent
        self._manifest = PromptManifest.model_validate(
            yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        )
        self._templates: dict[str, Template] = {}
        for name, spec in self._manifest.prompts.items():
            if spec.version != required_version:
                raise ValueError("prompt version differs from runtime configuration")
            path = (self._base / spec.file).resolve()
            if not path.is_relative_to(self._base):
                raise ValueError("prompt file must stay within the prompt directory")
            self._templates[name] = Template(path.read_text(encoding="utf-8"))

    def render(self, name: str, **variables: str) -> str:
        spec = self._manifest.prompts[name]
        if set(variables) != set(spec.input_variables):
            raise ValueError(f"incorrect template variables for {name}")
        return self._templates[name].substitute(variables)
