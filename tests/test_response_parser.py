from core.response_parser import parse_response

def test_plain_markdown_and_latex_are_preserved():
    text=r'Use $E=mc^2$ and \\Delta x.'; result=parse_response(text)
    assert result['answer']==text and result['graph']['kind']=='none'
def test_graph_block_is_extracted():
    result=parse_response('A parabola.\nGRAPH_JSON_START\n{"kind":"function","expression":"y=x^2"}\nGRAPH_JSON_END')
    assert result['answer']=='A parabola.' and result['graph']['kind']=='function'
def test_invalid_graph_does_not_destroy_answer():
    result=parse_response('Valid explanation. GRAPH_JSON_START {bad} GRAPH_JSON_END')
    assert 'Valid explanation.' in result['answer'] and result['graph']['kind']=='none'
