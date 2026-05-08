from src.utils import extract_json_object


def test_extract_json_from_plain_text():
    assert extract_json_object('{"a": 1}') == {"a": 1}


def test_extract_json_from_fenced_text():
    text = '```json\n{"a": 1}\n```'
    assert extract_json_object(text) == {"a": 1}


def test_extract_json_from_prose():
    text = 'Here is the result: {"a": 1, "b": 2}'
    assert extract_json_object(text) == {"a": 1, "b": 2}
