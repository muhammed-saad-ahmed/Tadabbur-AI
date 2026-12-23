from core.graph_engine import graph_from_spec

def test_valid_function_graph():
    fig = graph_from_spec({"kind":"function", "expression":"y = x^2", "x_min":-4, "x_max":4})
    assert fig is not None

def test_rejects_unsafe_expression():
    assert graph_from_spec({"kind":"function", "expression":"__import__('os').system('echo hi')"}) is None

def test_chart_graph():
    fig = graph_from_spec({"kind":"chart", "chart_type":"bar", "data":[{"x":"A","y":2},{"x":"B","y":3}]})
    assert fig is not None

def test_rejects_empty_chart():
    assert graph_from_spec({"kind":"chart", "data":[]}) is None

def test_rejects_extreme_exponents():
    assert graph_from_spec({"kind":"function", "expression":"x^1000000"}) is None
