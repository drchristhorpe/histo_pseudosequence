# histo-pseudosequence — design notes

## Purpose

Locate and read the NetMHCpan-4.1 MHC class I pseudosequence — the 34
peptide-contacting, polymorphic heavy-chain positions — on an arbitrary MHC
class I structure. Output is the residue at each position plus the query
residue numbers they occupy, so downstream analysis can restrict an
RMSD/confidence measurement to the peptide-binding interface.

## Why alignment-based transfer, not literal numbering

The 34 positions are defined on the canonical mature heavy-chain numbering
(bundled reference PDB 1hhk, HLA-A\*02:01). Query structures vary: some start at
a different residue number, some carry insertions/deletions, predicted models
may renumber. Reading position *N* literally on the query would silently pick
the wrong residue whenever numbering diverges.

Instead the query heavy chain is globally aligned (Biopython `PairwiseAligner`,
affine gaps tuned for near-identical MHC chains) onto the canonical sequence,
and each canonical position is transferred to the query residue that aligns to
it. Positions that fall in a gap are reported unmapped (`query_resseq=None`,
residue `-`). This is robust to numbering offsets and short indels, which is the
common case across crystal structures and predicted models of the same allele.

## Canonical self-check

Mapping the canonical reference onto itself must reproduce the HLA-A\*02:01
pseudosequence (`REFERENCE_PSEUDOSEQUENCE`). This is asserted in the test suite;
it guards against silent drift in the position list or the alignment parameters.

## Chain selection

The MHC heavy chain is auto-selected as the longest CA-bearing chain (β2m and
peptide are shorter), overridable with `--chain` / `chain=`.

## Scope (deliberately narrow)

The tool locates and reads the pseudosequence positions. It does **not** run
NetMHCpan, predict binding affinity, or score peptides. It complements
`histo_aligner` (common-frame superposition) and empirical contact-based tools;
the pseudosequence here is the fixed NetMHCpan-4.1 definition, not a
structure-specific contact set.

## Testing

Tests run against a real committed fixture (an aligned HLA-B\*53:01 structure) —
never synthetic coordinates — per the house convention that structure-handling
code is exercised on genuine PDBs.
