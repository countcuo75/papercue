import re
import subprocess
import sys
from typing import Literal

CheckStatus = Literal["EQUIVALENT", "NON_EQUIVALENT", "UNSUPPORTED", "SKIPPED"]

# Strict allowlist for safe arithmetic/algebraic expression verification
_ALLOWED_EXPR_RE = re.compile(r"^[0-9a-zA-Z_+\-*/^().,\s]+$")
_FORBIDDEN_TOKENS = (
    "__",
    "import",
    "eval",
    "exec",
    "open",
    "os",
    "sys",
    "subprocess",
    "lambda",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "class",
    "def",
)


def _is_safe_expression(expr: str) -> bool:
    if not expr or len(expr) > 200:
        return False
    lowered = expr.lower()
    if any(tok in lowered for tok in _FORBIDDEN_TOKENS):
        return False
    return bool(_ALLOWED_EXPR_RE.match(expr))


def check_equivalence(lhs: str, rhs: str, timeout_sec: float = 2.0) -> tuple[CheckStatus, str]:
    """Verify algebraic equivalence of two math expressions inside an isolated subprocess."""
    lhs_clean = lhs.strip().replace("^", "**")
    rhs_clean = rhs.strip().replace("^", "**")

    if not _is_safe_expression(lhs_clean) or not _is_safe_expression(rhs_clean):
        return "UNSUPPORTED", "Expression rejected by safety allowlist."

    worker_code = (
        "import sys, sympy as sp\n"
        "from sympy.parsing.sympy_parser import parse_expr\n"
        "lhs, rhs = sys.argv[1], sys.argv[2]\n"
        "safe_locals = {'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'exp': sp.exp, "
        "'log': sp.log, 'sqrt': sp.sqrt, 'pi': sp.pi, 'E': sp.E}\n"
        "e1 = parse_expr(lhs, local_dict=safe_locals, evaluate=True)\n"
        "e2 = parse_expr(rhs, local_dict=safe_locals, evaluate=True)\n"
        "diff = sp.simplify(e1 - e2)\n"
        "print('EQ' if diff == 0 else 'NEQ')\n"
    )

    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", worker_code, lhs_clean, rhs_clean],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "UNSUPPORTED", "Verification timed out."

    if proc.returncode != 0:
        return "UNSUPPORTED", "Failed to parse expression safely."

    result = proc.stdout.strip()
    if result == "EQ":
        return "EQUIVALENT", "Expressions are algebraically equivalent."
    if result == "NEQ":
        return "NON_EQUIVALENT", "Algebraic mismatch detected."
    return "UNSUPPORTED", "Unexpected verifier output."
