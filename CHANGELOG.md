# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-07-21

### Added

- `PseudosequenceMapper` and `map_pseudosequence()` — transfer the NetMHCpan-4.1
  34-position MHC class I pseudosequence onto an arbitrary MHC class I structure
  by sequence-guided alignment of the query heavy chain onto a canonical
  reference (bundled PDB 1hhk, HLA-A*02:01), returning the residue at each
  canonical position and its query residue number.
- `histo-pseudosequence` Click CLI: rich summary panel, `--quiet` (34-letter
  string only), `--json-file` (full per-position mapping), `--chain`,
  `--canonical`.
- Bundled canonical reference and `NETMHCPAN_41_POSITIONS`; a self-check that
  the canonical self-mapping reproduces the HLA-A*02:01 pseudosequence.
- Test suite over a real committed aligned HLA-B*53:01 fixture.
