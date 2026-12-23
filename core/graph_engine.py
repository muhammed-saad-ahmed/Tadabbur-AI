from __future__ import annotations
import ast, math, re
from typing import Any
import numpy as np
import plotly.graph_objects as go

_ALLOWED_FUNCS = {"sqrt": np.sqrt, "sin": np.sin, "cos": np.cos, "tan": np.tan, "log": np.log, "log10": np.log10, "exp": np.exp, "abs": np.abs}
_ALLOWED_NAMES = {"x", "pi", "e", *_ALLOWED_FUNCS.keys()}
_ALLOWED_NODES = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd, ast.Call, ast.Name, ast.Load, ast.Constant)


def _validate_expression(expression: str) -> ast.Expression:
    tree = ast.parse(expression, mode="eval")
    nodes = list(ast.walk(tree))
    if len(nodes) > 60:
        raise ValueError("Expression is too complex")
    for node in nodes:
        if not isinstance(node, _ALLOWED_NODES):
            raise ValueError("Unsupported expression element")
        if isinstance(node, ast.Name) and node.id not in _ALLOWED_NAMES:
            raise ValueError("Unknown function or variable")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_FUNCS or len(node.args) != 1 or node.keywords:
                raise ValueError("Unsupported function call")
        if isinstance(node, ast.Constant):
            if not isinstance(node.value, (int, float)) or abs(node.value) > 1_000_000:
                raise ValueError("Only bounded numeric constants are allowed")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if not isinstance(node.right, ast.Constant) or not isinstance(node.right.value, (int, float)) or abs(node.right.value) > 12:
                raise ValueError("Exponent is outside the supported range")
    return tree


def graph_from_spec(spec: dict[str, Any] | None):
    if not isinstance(spec, dict): return None
    kind = spec.get("kind")
    if kind == "chart":
        rows = spec.get("data", [])
        if not isinstance(rows, list) or not rows or len(rows) > 1000: return None
        pairs = [(r.get("x"), r.get("y")) for r in rows if isinstance(r, dict)]
        pairs = [(x, y) for x, y in pairs if isinstance(x, (int, float, str)) and isinstance(y, (int, float)) and math.isfinite(float(y))]
        if not pairs: return None
        xs, ys = zip(*pairs)
        chart_type = str(spec.get("chart_type", "line")).lower()
        fig = go.Figure()
        if chart_type == "bar": fig.add_trace(go.Bar(x=list(xs), y=list(ys), name="Values"))
        elif chart_type == "scatter": fig.add_trace(go.Scatter(x=list(xs), y=list(ys), mode="markers", name="Values"))
        else: fig.add_trace(go.Scatter(x=list(xs), y=list(ys), mode="lines+markers", name="Values"))
        fig.update_layout(height=430, margin=dict(l=35, r=20, t=45, b=40), template="plotly_white")
        return fig
    if kind != "function": return None
    expr = str(spec.get("expression", "")).strip()
    if not expr or len(expr) > 160: return None
    if "=" in expr:
        lhs, expr = expr.split("=", 1)
        if lhs.strip().lower() != "y": return None
    expr = expr.strip().replace("^", "**")
    expr = re.sub(r"(\d)\s*x\b", r"\1*x", expr)
    try:
        tree = _validate_expression(expr)
        xmin, xmax = float(spec.get("x_min", -10)), float(spec.get("x_max", 10))
        if not math.isfinite(xmin) or not math.isfinite(xmax) or xmin >= xmax or xmax - xmin > 200: return None
        x = np.linspace(max(-100, xmin), min(100, xmax), 500)
        env = {"x": x, "pi": np.pi, "e": np.e, **_ALLOWED_FUNCS}
        y = eval(compile(tree, "<graph-expression>", "eval"), {"__builtins__": {}}, env)
        y = np.asarray(y, dtype=float)
        if y.ndim == 0: y = np.full_like(x, float(y))
        if y.shape != x.shape: return None
        y[~np.isfinite(y)] = np.nan
    except Exception:
        return None
    fig = go.Figure(go.Scatter(x=x, y=y, mode="lines", name=expr))
    fig.update_layout(title=str(spec.get("expression", expr))[:100], xaxis_title=str(spec.get("x_label", "x"))[:40], yaxis_title=str(spec.get("y_label", "y"))[:40], height=430, margin=dict(l=35, r=20, t=55, b=40), template="plotly_white")
    return fig
