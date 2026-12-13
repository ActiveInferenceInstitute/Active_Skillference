"""Real curriculum parity across the native and portable representations."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest

from src.curriculum.catalog import build_curriculum
from src.curriculum.education import education_bundle


def test_education_catalog_matches_native_skills_and_both_edge_classes() -> None:
    root = Path(__file__).resolve().parents[1]
    graph = build_curriculum()
    bundle = education_bundle(graph)
    pointer = json.loads((root / "education-contract.json").read_text())
    assert pointer["contract"] == bundle["schema"]
    assert (
        hashlib.sha256((root / "specs/education/schema.json").read_bytes()).hexdigest()
        == pointer["schema_sha256"]
    )
    (path,) = pointer["bundles"]
    assert (root / path).read_text() == json.dumps(
        bundle, indent=2, ensure_ascii=False
    ) + "\n"
    native = {skill.skill_id.lower(): skill for skill in graph.skills}
    assert len(native) == len(graph.skills) == len(bundle["units"])
    for unit in bundle["units"]:
        skill = native[unit["unit_id"]]
        assert unit["title"] == skill.name
        assert unit["objectives"][0]["statement"] == skill.objective
        assert unit["stratum"] == skill.stratum.value
        assert unit["prerequisites"] == [p.lower() for p in skill.prerequisites]
        assert (root / unit["source_path"]).is_file()
    edges = {
        (edge["from_unit"], edge["to_unit"], edge["kind"])
        for edge in bundle["prerequisite_edges"]
    }
    assert len(edges) == len(bundle["prerequisite_edges"])
    assert edges == {
        (p.lower(), s.lower(), "hard") for p, s in graph.prerequisite_edges()
    } | {
        (related.lower(), key, "soft")
        for key, skill in native.items()
        for related in skill.related
    }


def test_related_cannot_silently_duplicate_an_actual_requirement() -> None:
    graph = build_curriculum()
    subject = next(
        s for s in graph.subjects if any(skill.prerequisites for skill in s.skills)
    )
    skill = next(skill for skill in subject.skills if skill.prerequisites)
    revised = replace(skill, related=skill.prerequisites)
    replacement = replace(
        subject, skills=tuple(revised if s == skill else s for s in subject.skills)
    )
    graph.subjects[graph.subjects.index(subject)] = replacement
    with pytest.raises(ValueError, match="Invalid soft relation"):
        education_bundle(graph)
