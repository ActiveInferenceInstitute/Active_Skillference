# `gnn/` — pinned GNN specification

`discrete_active_inference_agent.gnn.md` is the Generalized Notation Notation
specification of the discrete-agent kernel's generative model.
`upstream.json` records the parser pin: repository
`ActiveInferenceInstitute/Generalized_Notation_Notation`, tag `v5.4.0`, commit
`e2bba8ae2bb5c656558a59cfa5927229f3f4e436`.

`scripts/validate_gnn_spec.py` extracts that pinned commit with `git archive`
and validates the specification. `tests/test_gnn_conformance.py` checks the
specification against [`../src/kernels/active_inference.py`](../src/kernels/active_inference.py).
CI runs both in `gnn conformance (pinned)`.
