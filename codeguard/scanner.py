"""Core scanning logic for CodeGuard.

Lesson 001 — implement this file yourself.

Idea: parse source code into an AST with `ast.parse`, walk every node,
and report a `Finding` whenever a node matches an insecure pattern.
"""

from dataclasses import dataclass


@dataclass
class Finding:
    """One detected issue in a file."""

    rule_id: str   # e.g. "PY001"
    message: str   # human-readable explanation
    path: str      # file that was scanned
    line: int      # 1-based line number


def scan_source(source: str, path: str = "<string>") -> list[Finding]:
    """Return all findings for a string of Python source code.

    TODO (Lesson 001):
      - PY001: detect calls to eval()
      - PY002: detect calls to exec()
    Extra task:
      - PY003: detect pickle.loads() (hint: the call target is ast.Attribute)
    """
    raise NotImplementedError("Lesson 001: implement scan_source")


def scan_file(path: str) -> list[Finding]:
    """Read a file from disk and scan it.

    TODO (Lesson 001): open the file, read its text, call scan_source.
    """
    raise NotImplementedError("Lesson 001: implement scan_file")
