# histo-pseudosequence — CLAUDE.md

## What this is

Maps the NetMHCpan-4.1 MHC class I pseudosequence (34 peptide-contacting,
polymorphic heavy-chain positions) onto an MHC class I structure, reporting the
residue at each position and the query residue numbers. Ships three ways: Python
library (`import histo_pseudosequence`), Click CLI (`histo-pseudosequence`), and
a Claude skill (`skills/histo-pseudosequence/SKILL.md`). See `README.md` and
`docs/PLAN.md`. House conventions: `../CONVENTIONS.md`.

## Environment

Python 3.14+ (`.python-version` pinned to 3.14). Managed with `uv`:

```bash
uv sync            # create dev environment
uv run histo-pseudosequence --help
uv run pytest
```

Don't invoke a bare `python`/`pip` — always `uv run`.

## Layout

```
src/histo_pseudosequence/
  __init__.py           # public exports
  core.py               # PseudosequenceMapper + map_pseudosequence + result types
  cli.py                # Click CLI, entry point `main`
  reference_data.py     # NETMHCPAN_41_POSITIONS (34), canonical path, self-check value
  py.typed
  data/class_i_1hhk.pdb # bundled canonical reference (HLA-A*02:01)
tests/
  fixtures/1a1m_hla_b_53_01_aligned.pdb  # real aligned HLA-B*53:01 structure
  test_core.py
  test_cli.py
skills/histo-pseudosequence/SKILL.md
```

## Key invariants (— don't break these)

- **The 34 positions are fixed** (NetMHCpan-4.1). `NETMHCPAN_41_POSITIONS` is
  the canonical set; don't reorder or "deduplicate" — order is meaningful
  (pseudosequence strings are compared position-by-position).
- **Positions are on the canonical numbering, transferred by alignment** — never
  read the query at literal position N. A structure numbered from a different
  start, or with indels, must still map correctly; that's why the mapper
  sequence-aligns query→canonical rather than indexing by residue number.
- **Canonical self-map must equal `REFERENCE_PSEUDOSEQUENCE`** (HLA-A*02:01,
  `YFAMYGEKVAHTHVDTLYVRYHYYTWAVLAYTWY`). A test enforces this; if it breaks, the
  alignment or the position list changed and the tool is wrong.
- Auto chain selection = longest CA chain (the heavy chain), overridable with
  `--chain`.

## Testing

`uv run pytest`. Tests use a real committed fixture (an aligned HLA-B*53:01
prediction), never synthetic data — per the project-wide rule in
`../CONVENTIONS.md` §6.

## Scope

The CLI takes a structure and emits the pseudosequence + per-position mapping,
optionally as JSON. It does **not** compute binding affinity, run NetMHCpan, or
score peptides — it only locates and reads the pseudosequence positions. Don't
add further options without checking with the user first — this minimal surface
is deliberate.
