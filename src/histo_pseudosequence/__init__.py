"""Map the NetMHCpan-4.1 MHC class I pseudosequence positions onto a structure."""

from histo_pseudosequence.core import (
    PseudoPosition,
    PseudosequenceError,
    PseudosequenceMapper,
    PseudosequenceResult,
    load_structure,
    map_pseudosequence,
)
from histo_pseudosequence.reference_data import (
    DEFAULT_PSEUDOSEQUENCE_SCHEME,
    NETMHCPAN_41_POSITIONS,
    default_canonical_path,
)

__all__ = [
    "PseudoPosition",
    "PseudosequenceError",
    "PseudosequenceMapper",
    "PseudosequenceResult",
    "load_structure",
    "map_pseudosequence",
    "DEFAULT_PSEUDOSEQUENCE_SCHEME",
    "NETMHCPAN_41_POSITIONS",
    "default_canonical_path",
]
