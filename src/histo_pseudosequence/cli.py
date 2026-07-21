"""Click CLI for histo-pseudosequence."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel

from histo_pseudosequence.core import PseudosequenceError, PseudosequenceMapper
from histo_pseudosequence.reference_data import NETMHCPAN_41_POSITIONS


@click.command()
@click.argument("structure", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("-c", "--canonical", type=click.Path(exists=True, dir_okay=False, path_type=Path),
              default=None, help="Canonical reference structure (default: bundled 1hhk).")
@click.option("--chain", default=None, help="Force this MHC heavy chain id instead of auto-selecting.")
@click.option("--json-file", type=click.Path(dir_okay=False, path_type=Path), default=None,
              help="Also write the full mapping result as JSON.")
@click.option("--quiet", is_flag=True, help="Suppress the summary panel; print only the pseudosequence.")
def main(structure: Path, canonical: Path | None, chain: str | None,
         json_file: Path | None, quiet: bool) -> None:
    """Map the NetMHCpan-4.1 pseudosequence (34 peptide-contacting MHC positions)
    onto STRUCTURE and report the per-position residues."""
    console = Console()
    try:
        mapper = PseudosequenceMapper(canonical_path=canonical, positions=NETMHCPAN_41_POSITIONS)
        result = mapper.map(structure, chain=chain)
    except PseudosequenceError as exc:
        console.print(f"[red]error:[/red] {exc}")
        sys.exit(1)

    if json_file is not None:
        json_file.write_text(json.dumps(result.to_dict(), indent=2))

    if quiet:
        click.echo(result.pseudosequence)
        return

    body = (
        f"[bold]Chain[/bold]              {result.chain}\n"
        f"[bold]Scheme[/bold]             {result.scheme}\n"
        f"[bold]Positions mapped[/bold]   {result.n_mapped}/{result.n_positions}\n"
        f"[bold]Pseudosequence[/bold]     {result.pseudosequence}"
    )
    console.print(Panel(body, title=structure.name, expand=False))
    if json_file is not None:
        console.print(f"Wrote mapping JSON to {json_file}")


if __name__ == "__main__":
    main()
