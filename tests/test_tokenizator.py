from src.Tokenizer import Tokenizer
import pytest

@pytest.mark.parametrize(
    'values', [
        ["ls 123 994", "ls", ["123", "994"]],
        ["ls", "ls", []],
        ["rm -r '123   '", 'rm', ['-r', '123   ']]
    ]
)
def test_tokenize(values):
    tokenizer = Tokenizer(values[0])
    tokenizer.tokenize()
    assert tokenizer.tokens == values[2] and tokenizer.command == values[1]
