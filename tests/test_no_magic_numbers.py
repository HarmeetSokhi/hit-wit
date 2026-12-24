"""S1-AC2: core rule code reads its numbers from settings only.

The rule modules may use only the neutral numbers 0 and 1 (counters, indexes, steps).
Every other number, such as 120, 6, 3, 500, 50, 10, 100 and 2, must come from settings.toml.
"""
import ast
import os
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src" / "hitwit"
RULE_MODULES = ["game.py", "alphabet.py", "deck.py"]
NEUTRAL = {0, 1}


def numbers_in(path: Path) -> set[float]:
    found: set[float] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, (int, float))
            and not isinstance(node.value, bool)
        ):
            found.add(node.value)
    return found


# mutmut rewrites the source with helper code that contains other numbers, so this
# check only makes sense on the real files. mutmut sets MUTANT_UNDER_TEST while it runs.
@pytest.mark.skipif(
    os.environ.get("MUTANT_UNDER_TEST") is not None,
    reason="mutmut rewrites the source files",
)
@pytest.mark.parametrize("module", RULE_MODULES)
def test_S1_AC2_rule_modules_use_only_neutral_numbers(module):
    assert numbers_in(SRC / module) - NEUTRAL == set()


def test_S1_AC2_the_checker_notices_a_hard_coded_rule_number(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text("def clock():\n    return 120\n")
    assert numbers_in(bad) - NEUTRAL == {120}
