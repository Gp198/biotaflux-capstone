import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MCP_FILE = ROOT / "mcp" / "server" / "main.py"


def _tool_functions():
    tree = ast.parse(MCP_FILE.read_text(encoding="utf-8"))
    tools = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            decorated = any(
                isinstance(d, ast.Call)
                and isinstance(d.func, ast.Attribute)
                and d.func.attr == "tool"
                for d in node.decorator_list
            )
            if decorated:
                tools.append(node)
    return tools


def test_at_least_three_mcp_tools_exist():
    assert len(_tool_functions()) >= 3


def test_every_tool_has_args_returns_docstring():
    for tool in _tool_functions():
        doc = ast.get_docstring(tool) or ""
        assert "Args:" in doc, tool.name
        assert "Returns:" in doc, tool.name


def test_mcp_tool_layer_has_no_raw_http_requests():
    text = MCP_FILE.read_text(encoding="utf-8")
    assert "import requests" not in text
    assert "requests.get(" not in text
    assert "requests.post(" not in text


def test_mcp_has_real_write_tools():
    names = {t.name for t in _tool_functions()}
    assert {"create_investigation", "add_investigation_note", "add_species_to_watchlist"}.issubset(names)
