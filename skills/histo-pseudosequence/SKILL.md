---
name: histo-pseudosequence
description: Map the NetMHCpan-4.1 MHC class I pseudosequence (34 peptide-contacting heavy-chain positions) onto an MHC class I structure and report the residue at each position. Use when asked for the NetMHCpan pseudosequence of a structure, the MHC binding-groove/pocket positions, the peptide-contacting MHC residues, or the residue numbers of the pseudosequence positions in a given pMHC structure.
---

# histo-pseudosequence

`histo-pseudosequence` is a CLI tool (installed from the
`histo_pseudosequence` package) that maps the NetMHCpan-4.1 MHC class I
pseudosequence — 34 peptide-contacting, polymorphic heavy-chain positions —
onto an MHC class I structure file, reporting the residue at each position and
the query residue numbers they occupy. Invoke it with the Bash tool.

## When to use this skill

The user references an MHC class I `.pdb`/`.cif` structure and asks for its
NetMHCpan pseudosequence, its peptide-binding-groove/pocket positions, the
MHC residues that contact the peptide, or the residue numbers to restrict a
binding-interface analysis to.

## Checking availability

```bash
histo-pseudosequence --help
```

If this fails with "command not found", install it:

```bash
uv tool install histo_pseudosequence   # or: pip install histo_pseudosequence
```

(From a source checkout, use `uv run histo-pseudosequence ...` instead.)

## Usage

```
histo-pseudosequence STRUCTURE [-c/--canonical PATH] [--chain ID]
                      [--json-file PATH] [--quiet]
```

- **Default** (bundled 1hhk canonical numbering):
  `histo-pseudosequence structure.pdb`
- **Machine-readable per-position mapping**:
  `histo-pseudosequence structure.pdb --json-file result.json`
- **Just the 34-letter string**: `histo-pseudosequence structure.pdb --quiet`
- **Force a heavy chain**: `histo-pseudosequence structure.pdb --chain A`

## Interpreting output

- `Pseudosequence` — the 34 residues (one letter each), in canonical position
  order; `-` marks a position that did not align to the query.
- `Positions mapped` — how many of the 34 were transferred (34/34 is normal for
  an intact heavy chain).
- The JSON `positions` array gives, per entry, `canonical_position`,
  `query_resseq` (the residue number in the query structure — use these to
  restrict an RMSD/confidence analysis to the interface), and `residue`.

## Example

To restrict an MHC binding-interface RMSD to the pseudosequence, run with
`--json-file`, read `positions[].query_resseq`, and select those residues on
chain A of both prediction and ground truth.

Report the result back to the user in whatever form they asked for — this skill
only tells you how to obtain it. It complements `histo-aligner` (put structures
in a common frame first) and `histo-neighbours` (empirical contact maps).
