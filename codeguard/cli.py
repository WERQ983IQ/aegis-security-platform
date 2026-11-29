"""Command-line entry point: `codeguard <path>` or `python -m codeguard <path>`.

Lesson 001 — implement this file yourself.
"""


def main(argv: list[str] | None = None) -> int:
    """Run CodeGuard and return a process exit code.

    TODO (Lesson 001):
      - read the target path from argv (hint: argparse)
      - call the scanner
      - print each finding as "path:line  RULE  message"
      - return 1 if anything was found, 0 otherwise
    """
    raise NotImplementedError("Lesson 001: implement main")


if __name__ == "__main__":
    raise SystemExit(main())
