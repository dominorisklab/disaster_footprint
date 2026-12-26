"""Run a bundled example or an edited CSV and JSON case."""

import argparse
from pathlib import Path

from ._version import __version__
from .scenarios import DEMO_FILES, copy_demo, run_case, run_demo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"disaster_footprint {__version__}")
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init", help="copy the example inputs to a new directory")
    init.add_argument("directory", type=Path)
    demo = commands.add_parser("demo", help="run a bundled example")
    for command in (demo, init):
        command.add_argument("--case", choices=DEMO_FILES, default="labor")
    run = commands.add_parser("run", help="simulate a directory containing scenario.json")
    run.add_argument("directory", type=Path)
    for command in (demo, run):
        command.add_argument("-o", "--output", type=Path, default=Path("output"))
        command.add_argument("--plot", action="store_true")
    args = parser.parse_args()

    try:
        if args.action == "init":
            copy_demo(args.directory, args.case)
            print(f"Editable inputs saved to {args.directory.resolve()}")
            return
        if not args.plot and (args.output / "recovery.png").exists():
            parser.error("Existing recovery.png would be stale. Use --plot or another -o folder.")
        result = run_demo(args.case) if args.action == "demo" else run_case(args.directory)
        result.export(args.output)
        if args.plot:
            ax = result.plot_recovery()
            ax.figure.savefig(args.output / "recovery.png", dpi=160)
        print(result.summary().round(3).to_string())
        print(f"Saved to {args.output.resolve()}")
    except (KeyError, TypeError, ValueError, OSError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
