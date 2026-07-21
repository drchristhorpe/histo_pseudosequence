"""Map the NetMHCpan-4.1 pseudosequence positions onto an MHC Class I structure.

The 34 canonical positions are defined on the reference heavy-chain numbering
(bundled PDB 1hhk, HLA-A*02:01). For an arbitrary MHC structure whose numbering
may differ, the positions are transferred by a sequence-guided alignment of the
query heavy chain onto the canonical: each canonical position maps to the query
residue aligned to it. This is robust to insertions/deletions and to structures
that start at a different residue number.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from Bio.Align import PairwiseAligner
from Bio.PDB import MMCIFParser, PDBParser
from Bio.PDB.Structure import Structure
from Bio.SeqUtils import seq1

from histo_pseudosequence.reference_data import (
    NETMHCPAN_41_POSITIONS,
    REFERENCE_PSEUDOSEQUENCE,
    default_canonical_path,
)

_THREE_TO_ONE_GAP = "X"


class PseudosequenceError(ValueError):
    """Raised when the pseudosequence cannot be mapped onto a structure."""


def load_structure(path: str | Path, structure_id: str | None = None) -> Structure:
    """Parse a ``.pdb``/``.ent`` or ``.cif``/``.mmcif`` structure file."""
    path = Path(path)
    sid = structure_id or path.stem
    suffix = path.suffix.lower()
    if suffix in (".cif", ".mmcif"):
        parser = MMCIFParser(QUIET=True)
    elif suffix in (".pdb", ".ent"):
        parser = PDBParser(QUIET=True)
    else:
        raise PseudosequenceError(f"Unsupported structure format: {path.suffix!r}")
    return parser.get_structure(sid, str(path))


def _make_aligner() -> PairwiseAligner:
    """A global protein aligner tuned for near-identical MHC heavy chains."""
    aligner = PairwiseAligner()
    aligner.mode = "global"
    aligner.open_gap_score = -10.0
    aligner.extend_gap_score = -0.5
    aligner.match_score = 2.0
    aligner.mismatch_score = -1.0
    aligner.end_gap_score = 0.0
    return aligner


def _ca_residues(chain) -> list:
    """Ordered standard amino-acid residues bearing a CA atom."""
    return [r for r in chain if r.id[0] == " " and "CA" in r]


def _ca_sequence(chain) -> tuple[str, list]:
    """One-letter sequence and the parallel residue list for a chain."""
    residues = _ca_residues(chain)
    seq = "".join(seq1(r.resname, custom_map={}, undef_code=_THREE_TO_ONE_GAP) for r in residues)
    return seq, residues


def _longest_chain(model):
    """The chain with the most CA-bearing residues — the MHC heavy chain."""
    chains = [c for c in model if _ca_residues(c)]
    if not chains:
        raise PseudosequenceError("No protein chains with CA atoms found")
    return max(chains, key=lambda c: len(_ca_residues(c)))


def _select_heavy_chain(model, chain_id: str | None):
    if chain_id is not None:
        if chain_id not in [c.id for c in model]:
            raise PseudosequenceError(f"Chain {chain_id!r} not found in structure")
        chain = model[chain_id]
        if not _ca_residues(chain):
            raise PseudosequenceError(f"Chain {chain_id!r} has no CA residues")
        return chain
    return _longest_chain(model)


@dataclass
class PseudoPosition:
    """One pseudosequence position mapped onto a query structure."""

    canonical_position: int
    query_resseq: int | None
    residue: str  # one-letter, or "-" if unmapped/gap


@dataclass
class PseudosequenceResult:
    """The outcome of mapping the pseudosequence onto one structure."""

    structure_path: Path
    chain: str
    scheme: str
    positions: list[PseudoPosition]
    pseudosequence: str
    n_positions: int
    n_mapped: int
    structure: Structure = field(repr=False)

    @property
    def mapped_resseqs(self) -> list[int]:
        """Query residue numbers for the mapped pseudosequence positions."""
        return [p.query_resseq for p in self.positions if p.query_resseq is not None]

    def to_dict(self) -> dict[str, object]:
        """A JSON-serializable view (omits ``structure``)."""
        return {
            "structure_path": str(self.structure_path),
            "chain": self.chain,
            "scheme": self.scheme,
            "pseudosequence": self.pseudosequence,
            "n_positions": self.n_positions,
            "n_mapped": self.n_mapped,
            "positions": [
                {
                    "canonical_position": p.canonical_position,
                    "query_resseq": p.query_resseq,
                    "residue": p.residue,
                }
                for p in self.positions
            ],
        }


class PseudosequenceMapper:
    """Parses the canonical reference once; ``.map()`` transfers the NetMHCpan-4.1
    pseudosequence positions onto any MHC Class I structure.

    >>> mapper = PseudosequenceMapper()          # bundled 1hhk, 34 positions
    >>> result = mapper.map("1a1m_aligned.pdb")
    >>> result.pseudosequence, result.n_mapped
    """

    def __init__(
        self,
        canonical_path: str | Path | None = None,
        positions: tuple[int, ...] = NETMHCPAN_41_POSITIONS,
        scheme: str = "netmhcpan_4.1",
    ) -> None:
        self.canonical_path = Path(canonical_path) if canonical_path else default_canonical_path()
        self.positions = tuple(positions)
        self.scheme = scheme
        canonical = load_structure(self.canonical_path, structure_id="canonical")
        self.canonical_chain = _longest_chain(canonical[0])
        self.canonical_seq, self.canonical_residues = _ca_sequence(self.canonical_chain)
        self._canon_resseq_to_index = {
            r.id[1]: i for i, r in enumerate(self.canonical_residues)
        }
        self._aligner = _make_aligner()
        missing = [p for p in self.positions if p not in self._canon_resseq_to_index]
        if missing:
            raise PseudosequenceError(
                f"Canonical reference lacks pseudosequence positions: {missing}"
            )

    def map(self, structure_path: str | Path, chain: str | None = None) -> PseudosequenceResult:
        structure_path = Path(structure_path)
        structure = load_structure(structure_path)
        model = structure[0]
        query_chain = _select_heavy_chain(model, chain)
        query_seq, query_residues = _ca_sequence(query_chain)

        alignment = self._aligner.align(self.canonical_seq, query_seq)[0]
        # Map canonical sequence index -> query sequence index via aligned columns.
        canon_to_query: dict[int, int] = {}
        canon_aln, query_aln = alignment.indices  # two aligned index arrays, -1 = gap
        for ci, qi in zip(canon_aln, query_aln):
            if ci >= 0 and qi >= 0:
                canon_to_query[int(ci)] = int(qi)

        positions: list[PseudoPosition] = []
        for pos in self.positions:
            canon_idx = self._canon_resseq_to_index[pos]
            q_idx = canon_to_query.get(canon_idx)
            if q_idx is None:
                positions.append(PseudoPosition(pos, None, "-"))
            else:
                qres = query_residues[q_idx]
                positions.append(
                    PseudoPosition(pos, qres.id[1], seq1(qres.resname, undef_code="X"))
                )

        pseudo = "".join(p.residue for p in positions)
        n_mapped = sum(1 for p in positions if p.query_resseq is not None)
        return PseudosequenceResult(
            structure_path=structure_path,
            chain=query_chain.id,
            scheme=self.scheme,
            positions=positions,
            pseudosequence=pseudo,
            n_positions=len(self.positions),
            n_mapped=n_mapped,
            structure=structure,
        )


def map_pseudosequence(
    structure_path: str | Path,
    canonical_path: str | Path | None = None,
    positions: tuple[int, ...] = NETMHCPAN_41_POSITIONS,
    chain: str | None = None,
    scheme: str = "netmhcpan_4.1",
) -> PseudosequenceResult:
    """One-shot convenience wrapper (parses the canonical once internally)."""
    mapper = PseudosequenceMapper(canonical_path=canonical_path, positions=positions, scheme=scheme)
    return mapper.map(structure_path, chain=chain)
