# Release Readiness Inventory

Date: 2026-12-23

Scope: local `Active_Skillference` checkout only. This inventory records the current git-visible release state and remaining external release blockers; generation and validation do not create a public release, DOI, pull request, or destructive cleanup.

## Dirty Worktree Snapshot

`git status --short` currently reports 0 rows outside this inventory file. The detailed file lists below contain 0 modified tracked paths and 0 untracked paths requiring intentional add or exclusion before a release commit.

Tracked diff summary outside this inventory file from `git diff --stat -- . ':(exclude)docs/publication/release_readiness_inventory.md'`: `0 files changed`.

## Modified Tracked Files

- None.

## Untracked Files Requiring Intentional Add Later

These files are visible to `git ls-files -o --exclude-standard` and must be intentionally reviewed before any release commit:

- None.

## Generated Or Ignored Surfaces

The validator confirms these examples are ignored by git, so generated publication and local runtime outputs can be refreshed without becoming tracked release sources by accident:

- `output/pdf/_combined_manuscript.aux`
- `output/pdf/_combined_manuscript.log`
- `output/slides/00_abstract_slides.aux`
- `output/slides/00_abstract_slides.log`
- `.active_skillference_local/dashboard.log`
- `.active_skillference_local/skilltree_auth.json`

## Key Artifact Hashes

These SHA-256 rows are local reproducibility evidence for generated bundle artifacts present at validation time. They do not imply a public archive, DOI, clean release tag, or cross-machine bitwise guarantee.

- `output/data/claims.json` | sha256: `68bcc9ec67b536dbfececa6dc2257bb12e9edabed1cfd728dad436287618ada6` | bytes: 12606
- `output/data/manuscript_variables.json` | sha256: `3f33c030d307410a276c6ee92fa1ff0a94795894b0cd654bfd0b991528c69354` | bytes: 5890
- `output/data/skilltree_project.json` | sha256: `15471702d831a329d43938c859586c55584dd850f6aa44bc2e2b371f520b862f` | bytes: 3702928
- `output/figures/figure_registry.json` | sha256: `f97d75358b2cfa95baa5c61703acc8e5b76ad80859b50fd9292038cb7c417413` | bytes: 112583
- `output/figures/curriculum_dag.png` | sha256: `65a3f90195e3b200df553b07f970bc7eda01662095a51d763a04dfc58f5a16a4` | bytes: 471719
- `output/figures/dependency_strata_flow.png` | sha256: `327e5d56cde44d23cf2e880ece0b67c4db0699cf11968355f85866b2886f1bd5` | bytes: 217940
- `output/figures/assessment_depth_matrix.png` | sha256: `3190310445dbe73501bac8a934c2704cd86b22131aab27ebb5f9232deefb7f25` | bytes: 161882
- `output/figures/curriculum_stratum_balance.png` | sha256: `37823612f2313cadd6998e342e4fa25d7d6ac99866f3b58303d54d3e8462c5af` | bytes: 183573
- `output/figures/free_energy_descent.png` | sha256: `95be45eec9ddd50f3c6dd580fea3409f8c57e070e60cd0528b66cfad807eaec8` | bytes: 116765
- `output/figures/efe_decomposition.png` | sha256: `1c530346f9017ddfcfa097ef8938bd6347f6b23da90223643efe6481459c3e98` | bytes: 138877
- `output/figures/planning_lookahead.png` | sha256: `3f5d80608b50a6c11d74807b36de65e37a45169b0749202b9d1e7839b3a96fe4` | bytes: 111577
- `output/figures/predictive_coding_descent.png` | sha256: `c906ba8113a55c66d55347c3b2b64d8906319a2358231facfd161e56d8aa999e` | bytes: 114669
- `output/figures/graph_bottlenecks.png` | sha256: `4258a3c3c0bb43585131b34e54ea850236a66025fa2b9cb7cbe24aaf87e2d875` | bytes: 202899
- `output/figures/skill_neighborhood_paths.png` | sha256: `93cb8ecf1157a5bb2168732ec9358c6a928b7c74b2f1b7313c993c382294dca5` | bytes: 267375
- `output/figures/semantic_prerequisite_coverage.png` | sha256: `fdf9930aa74f9013666b8ab881495e4691bc0aa636158cb19400f855a5d0e5d5` | bytes: 111970
- `output/figures/validation_intent_mismatch_matrix.png` | sha256: `68148e96272dca6c0ae65f00d297c6e067a62197887b587c173435d4a0b7d9cf` | bytes: 171188
- `output/figures/visual_evidence_contract_ladder.png` | sha256: `a615710d1794235a8f0001af6fe56abb14289dcd5d3b0284a6c1269183eea591` | bytes: 144060
- `output/figures/kernel_sensitivity_profiles.png` | sha256: `1056149069ccf981f3fe988200c382a6b76bb180ef59a54054457638e74832d3` | bytes: 194496
- `output/figures/vfe_efe_skilltree_bridge.png` | sha256: `02239870c72787d8a41b3c3e33583eca770c65f121bd4131f4a3b7e3140242f7` | bytes: 422160
- `output/figures/scholarship_coverage.png` | sha256: `0822230229357b94f916b248e47bfd7270857726a45af6eded4bdc5491262616` | bytes: 329146
- `output/figures/open_science_source_map.png` | sha256: `684b51c161b1548e79cb2e361bba1ddd4ca028e2f31b7804afedde534e6980bb` | bytes: 182507
- `output/figures/validation_surface_matrix.png` | sha256: `2bcbc7f3c518a45eb3bd4ab414fbb3b9b5c2a317e745d612d569fad01c117b5f` | bytes: 271846
- `output/figures/scholarship_source_health.png` | sha256: `740df2631e3e2a60353e6ed0744ee59124cf7fe7e419aa149de97fdefca69d6e` | bytes: 141098
- `output/figures/scientific_evidence_matrix.png` | sha256: `645dd5122b6bfecb86a12efd40745993065fe453347d07bcefd15f251a9d2bb3` | bytes: 104366
- `output/figures/roadmap_risk.png` | sha256: `e9b8aa37d5c2843575edc5a04f16f7fbc06de19b5a1922388291fad5090942bf` | bytes: 111081
- `output/figures/app_operational_snapshot.png` | sha256: `f19bd9d53485e948aab051c1e9c6b0719405cdd0f9dbaacdc30c8cae6ec2d3c4` | bytes: 184697
- `output/figures/app_official_learner_view.png` | sha256: `f95999a62f644b6c238177d1a30d200cd9480479f3ed756de7f68606c8144a2b` | bytes: 116303
- `output/figures/app_curriculum_learn_material.png` | sha256: `57f4de880810c6d8467b92e80363b0028256b9ca4ce0096a7f568f01ba119f3b` | bytes: 246197
- `output/figures/app_dependency_graph.png` | sha256: `4534faa1d92f540d5b2c95b086096c394eef6611adf3a9bab2870c697efc352b` | bytes: 279253
- `output/figures/app_runtime_deployment_matrix.png` | sha256: `aa5b8540e98a8446da6101bac0f065b4e35adbd10d48ead7ebcde9cadac56317` | bytes: 170462

## Evidence Commands

- `git status --short (excluding docs/publication/release_readiness_inventory.md)`
- `git ls-files -o --exclude-standard`
- `git diff --check`
- `git diff --stat -- . ':(exclude)docs/publication/release_readiness_inventory.md'`
- `uv run python scripts/validate_release_readiness_inventory.py`

## Remaining Release Blockers

- The repository is reachable and advertises refs. Advertised-ref probe: `git ls-remote --refs https://github.com/ActiveInferenceInstitute/Active_Skillference.git`. Current probe: reachable (refs present). Release approval, public archive availability and DOI publication require independent evidence.
- Live full-stack rehearsal remains blocked until `docker info` reaches the Docker/Colima daemon. Current probe: blocked (failed to connect to the docker API at unix:///var/run/docker.sock; check if the path is correct and if the daemon is running: dial unix /var/run/docker.sock: connect: no such file or directory).
- Cross-vendor security audit evidence is closed as a point-in-time static Forge/GPT-5.4 review in tasks.yaml. That does not create operational security assurance, dependency/supply-chain coverage, secrets-in-git-history coverage, or dynamic runtime penetration testing.
- Branch hygiene is clean for this checkout: `git status --short` reports no tracked or untracked project paths.

Once Docker is reachable, run the app-ready proof first, then full dependency parity:

- `uv run python scripts/validate_full_app_stack.py --app-ready --skip-regenerate`
- `uv run python scripts/validate_full_app_stack.py --skip-regenerate`
