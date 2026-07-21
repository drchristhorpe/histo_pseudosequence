"""Bundled canonical reference and the NetMHCpan-4.1 pseudosequence positions."""

from __future__ import annotations

from pathlib import Path

# NetMHCpan-4.1 MHC class I pseudosequence: 34 peptide-contacting positions
# (residues within ~4.0 Å of the bound peptide in pMHC crystal structures that
# are polymorphic across HLA-A/-B/-C), on the mature HLA heavy-chain numbering.
# Nielsen et al. 2007; Reynisson et al. 2020 (NetMHCpan-4.1).
NETMHCPAN_41_POSITIONS: tuple[int, ...] = (
    7, 9, 24, 45, 59, 62, 63, 66, 67, 69, 70, 73, 74, 76, 77, 80, 81, 84,
    95, 97, 99, 114, 116, 118, 143, 147, 150, 152, 156, 158, 159, 163, 167, 171,
)
"""The 34 canonical NetMHCpan-4.1 pseudosequence positions (canonical numbering)."""

DEFAULT_PSEUDOSEQUENCE_SCHEME = "netmhcpan_4.1"
"""Identifier for the default (only bundled) pseudosequence scheme."""

# Reference HLA-A*02:01 pseudosequence at the 34 positions on the bundled 1hhk
# structure — a self-check value; the mapping is validated against this at load.
REFERENCE_PSEUDOSEQUENCE = "YFAMYGEKVAHTHVDTLYVRYHYYTWAVLAYTWY"


def default_canonical_path() -> Path:
    """Path to the bundled canonical MHC Class I reference structure (PDB 1hhk)."""
    return Path(__file__).parent / "data" / "class_i_1hhk.pdb"
