# Active Inference Skills for Active_Skillference

Use this portable bundle to choose a procedure and record what its result supports.

| Skill | Observable output | Role |
| --- | --- | --- |
| [Choose a learning path](aii-choose-learning-path/SKILL.md) | Short lesson sequence with exact source links | Task skill |

## Choose a workflow

- [repo-1329128138](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/src/curriculum/README.md) uses `unspecified runtime`. Catalogue status `reference`. Documentary route.
- [skillference-worked-bayes](https://github.com/ActiveInferenceInstitute/Active_Skillference/blob/8d43314db5930f038a5e6cce377ec5884559c514/docs/guides/quickstart.md) uses `no-install`. Catalogue status `reference`. Documentary route.

The source links identify reviewed procedures. Check the runtime, input and revision listed by the route before using a retained check as evidence. Record a new observation separately.

## Install or refresh

Use the [pinned Active Inference Skills source](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/a51b4323f4aab07011948cb223203b9410a256e5) with Python 3.14 or 3.15. Set the source and destination to your checkouts. Review the dry run before installing in a project.

```sh
skills_source=/path/to/aii-active-inference-skills
project=/path/to/agent-project
test "$(git -C "$skills_source" rev-parse HEAD)" = "a51b4323f4aab07011948cb223203b9410a256e5" && \
PYTHONPATH="$skills_source/src" python3.14 -m aii_skills export \
  --target codex --out "$project" --repository ActiveInferenceInstitute/Active_Skillference --dry-run
```

For Claude Code use `--target claude`. For Markdown that can be read without agent discovery use `--target portable`. An existing managed installation can be upgraded after inspecting conflicts. A fresh export to an empty staging directory gives an independent copy for comparison.

The [selection receipt](repository-selection.json) records the host baseline, source revision, closure and route evidence. The [install manifest](.aii-skills-install.json) maps files to SHA-256 hashes. Each skill directory carries its own license and notices.
