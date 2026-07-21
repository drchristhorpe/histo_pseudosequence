"""CLI tests."""

import json
from pathlib import Path

from click.testing import CliRunner

from histo_pseudosequence.cli import main
from histo_pseudosequence.reference_data import REFERENCE_PSEUDOSEQUENCE, default_canonical_path

FIXTURE = Path(__file__).parent / "fixtures" / "1a1m_hla_b_53_01_aligned.pdb"


def test_cli_runs_and_reports_pseudosequence():
    runner = CliRunner()
    result = runner.invoke(main, [str(FIXTURE)])
    assert result.exit_code == 0
    assert "Pseudosequence" in result.output


def test_cli_quiet_prints_only_sequence():
    runner = CliRunner()
    result = runner.invoke(main, [str(FIXTURE), "--quiet"])
    assert result.exit_code == 0
    line = result.output.strip()
    assert len(line) == 34


def test_cli_canonical_self_check():
    runner = CliRunner()
    result = runner.invoke(main, [str(default_canonical_path()), "--quiet"])
    assert result.exit_code == 0
    assert result.output.strip() == REFERENCE_PSEUDOSEQUENCE


def test_cli_json_file(tmp_path):
    runner = CliRunner()
    out = tmp_path / "r.json"
    result = runner.invoke(main, [str(FIXTURE), "--json-file", str(out)])
    assert result.exit_code == 0
    data = json.loads(out.read_text())
    assert data["n_mapped"] == 34
    assert len(data["positions"]) == 34


def test_cli_bad_chain_exits_nonzero():
    runner = CliRunner()
    result = runner.invoke(main, [str(FIXTURE), "--chain", "Z"])
    assert result.exit_code == 1
