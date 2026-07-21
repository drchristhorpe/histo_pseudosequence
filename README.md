# histo-pseudosequence

Map the **NetMHCpan-4.1 MHC class I pseudosequence** — the 34
peptide-contacting, polymorphic positions of the MHC heavy chain — onto an
MHC class I structure, reporting the residue at each position and the query
residue numbers they occupy.

Built on [Biopython](https://biopython.org/), it ships as:

- a Python library — `import histo_pseudosequence`
- a CLI tool — `histo-pseudosequence`
- a [Claude Code / Claude Desktop skill](skills/histo-pseudosequence/SKILL.md)

Requires Python 3.14+.

## Install

```bash
uv sync                 # dev environment, from a checkout
uv tool install .       # install the CLI globally
# or
pip install .
```

## CLI usage

```
histo-pseudosequence STRUCTURE [-c/--canonical PATH] [--chain ID]
                      [--json-file PATH] [--quiet]
```

- `STRUCTURE` — a `.pdb`/`.ent` or `.cif`/`.mmcif` MHC class I structure.
- `--canonical`, `-c` — reference structure defining the canonical numbering
  (default: bundled PDB 1hhk, HLA-A\*02:01).
- `--chain` — force this heavy-chain id instead of auto-selecting the longest.
- `--json-file` — also write the full per-position mapping as JSON.
- `--quiet` — print only the 34-character pseudosequence.

```bash
$ histo-pseudosequence 1a1m_aligned.pdb
╭──────────── 1a1m_aligned.pdb ─────────────╮
│ Chain              A                        │
│ Scheme             netmhcpan_4.1            │
│ Positions mapped   34/34                    │
│ Pseudosequence     YYATYRNIFTNTYENIAYIRYDSYTWAVLAYLWY │
╰─────────────────────────────────────────────╯
```

## The pseudosequence

NetMHCpan represents each MHC molecule by a fixed-length **pseudosequence**: a
selection of heavy-chain positions in contact with the bound peptide (within
~4 Å) that are polymorphic across HLA-A/-B/-C. NetMHCpan-4.1 uses **34
positions** (mature heavy-chain numbering):

```
7, 9, 24, 45, 59, 62, 63, 66, 67, 69, 70, 73, 74, 76, 77, 80, 81, 84,
95, 97, 99, 114, 116, 118, 143, 147, 150, 152, 156, 158, 159, 163, 167, 171
```

These positions are defined on the canonical reference numbering. For a query
structure with different numbering, each canonical position is transferred to
the query residue **aligned** to it (sequence-guided), so the mapping is robust
to numbering offsets, insertions and deletions.

## Library usage

```python
from histo_pseudosequence import map_pseudosequence

result = map_pseudosequence("1a1m_aligned.pdb")   # PseudosequenceResult
result.pseudosequence        # "YYATYRNIFTNTYENIAYIRYDSYTWAVLAYLWY"
result.n_mapped              # 34
result.mapped_resseqs        # query residue numbers of the 34 positions
result.positions[0]          # PseudoPosition(canonical_position=7, query_resseq=7, residue="Y")
result.to_dict()             # JSON-serializable
```

## Notes and limitations

- Auto chain selection picks the longest CA chain (the MHC heavy chain) — force
  it with `--chain` if a structure is unusual.
- Positions that do not align to any query residue are reported with
  `query_resseq=None` and residue `-`; `n_mapped` counts the rest.
- The bundled reference is HLA-A\*02:01 (1hhk); its self-mapping reproduces the
  canonical HLA-A\*02:01 pseudosequence, checked in the test suite.

## Development

```bash
uv sync && uv run pytest
```

Tests run against a real committed fixture (an aligned HLA-B\*53:01 structure),
never synthetic data. See `docs/PLAN.md` for design rationale and
`CHANGELOG.md` for release history.
