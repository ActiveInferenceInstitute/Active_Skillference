"""Project the validated skill graph into the shared education contract."""

from __future__ import annotations

import re
from typing import Any

from .graph import CurriculumGraph


def education_bundle(graph: CurriculumGraph) -> dict[str, Any]:
    """Keep advisory links separate from actual requirements and preserve objectives."""
    graph.validate()
    keys: dict[str, str] = {}
    used: set[str] = set()
    for skill in graph.skills:
        key = skill.skill_id.lower()
        if key in used or not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", key):
            raise ValueError(f"Invalid or colliding education id: {skill.skill_id}")
        keys[skill.skill_id] = key
        used.add(key)

    units = []
    edges = []
    for skill in graph.topological_order():
        key = keys[skill.skill_id]
        units.append(
            {
                "unit_id": key,
                "title": skill.name,
                "stratum": skill.stratum.value,
                "objectives": [
                    {"objective_id": "objective", "statement": skill.objective}
                ],
                "prerequisites": [keys[source] for source in skill.prerequisites],
                "source_path": "src/curriculum/catalog.py",
            }
        )
        seen = {skill.skill_id}
        for kind, sources in (("hard", skill.prerequisites), ("soft", skill.related)):
            for source in sources:
                if source in seen or source not in keys:
                    raise ValueError(f"Invalid {kind} relation: {source} -> {key}")
                seen.add(source)
                reason = (
                    f"{skill.skill_id} requires {source} in the curriculum."
                    if kind == "hard"
                    else f"{skill.skill_id} lists {source} as related reading."
                )
                edges.append(
                    {
                        "from_unit": keys[source],
                        "to_unit": key,
                        "kind": kind,
                        "rationale": reason,
                    }
                )
    return {
        "schema": "education-contract/v1",
        "provenance": {
            "repository": "ActiveInferenceInstitute/Active_Skillference",
            "generator": "uv run python scripts/build_curriculum.py --education",
        },
        "units": units,
        "prerequisite_edges": edges,
        "glossary": [],
    }
