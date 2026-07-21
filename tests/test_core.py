"""Core mapping tests, run against real committed fixtures."""

from pathlib import Path

import pytest

from histo_pseudosequence.core import PseudosequenceError, PseudosequenceMapper, map_pseudosequence
from histo_pseudosequence.reference_data import (
    NETMHCPAN_41_POSITIONS,
    REFERENCE_PSEUDOSEQUENCE,
    default_canonical_path,
)

FIXTURES = Path(__file__).parent / "fixtures"
FIXTURE = FIXTURES / "1a1m_hla_b_53_01_aligned.pdb"


def test_thirty_four_positions():
    assert len(NETMHCPAN_41_POSITIONS) == 34
    assert len(set(NETMHCPAN_41_POSITIONS)) == 34  # no duplicates


def test_canonical_self_map_matches_reference():
    """Mapping the canonical onto itself must reproduce the HLA-A*02:01 pseudosequence."""
    mapper = PseudosequenceMapper()
    result = mapper.map(default_canonical_path())
    assert result.n_mapped == 34
    assert result.pseudosequence == REFERENCE_PSEUDOSEQUENCE


def test_map_real_structure_all_positions():
    result = map_pseudosequence(FIXTURE)
    assert result.chain == "A"
    assert result.n_positions == 34
    assert result.n_mapped == 34
    assert len(result.pseudosequence) == 34
    assert "-" not in result.pseudosequence


def test_different_allele_differs_from_reference():
    """HLA-B*53:01 fixture must differ from the HLA-A*02:01 canonical at polymorphic positions."""
    result = map_pseudosequence(FIXTURE)
    assert result.pseudosequence != REFERENCE_PSEUDOSEQUENCE


def test_mapped_resseqs_are_sorted_and_unique():
    result = map_pseudosequence(FIXTURE)
    rs = result.mapped_resseqs
    assert len(rs) == len(set(rs))
    assert rs == sorted(rs)


def test_to_dict_is_serializable():
    import json

    result = map_pseudosequence(FIXTURE)
    payload = json.dumps(result.to_dict())
    assert "pseudosequence" in payload


def test_bad_chain_raises():
    with pytest.raises(PseudosequenceError):
        map_pseudosequence(FIXTURE, chain="Z")


def test_unsupported_format_raises(tmp_path):
    bad = tmp_path / "x.txt"
    bad.write_text("not a structure")
    with pytest.raises(PseudosequenceError):
        map_pseudosequence(bad)
