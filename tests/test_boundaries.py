"""ADR 0002: only the UI module may import Streamlit. The rules stay pure Python."""
import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "hitwit"
UI_MODULES = {"ui.py"}


def imports_streamlit(path: Path) -> bool:
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import) and any(a.name.split(".")[0] == "streamlit" for a in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "streamlit":
            return True
    return False


def test_ADR0002_only_ui_modules_import_streamlit():
    offenders = [
        p.name for p in sorted(SRC.glob("*.py")) if p.name not in UI_MODULES and imports_streamlit(p)
    ]
    assert offenders == []


def test_ADR0002_the_ui_module_does_import_streamlit():
    assert imports_streamlit(SRC / "ui.py")


def test_ADR0002_the_checker_notices_an_import(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text("import streamlit as st\n")
    assert imports_streamlit(bad)
    bad.write_text("from streamlit.testing.v1 import AppTest\n")
    assert imports_streamlit(bad)
    bad.write_text("import json\n")
    assert not imports_streamlit(bad)
