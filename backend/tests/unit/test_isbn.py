import pytest

from app.domain.exceptions import InvalidISBNError
from app.domain.value_objects.isbn import ISBN


def test_valid_isbn13_is_normalized():
    isbn = ISBN("978-0-451-52493-5")
    assert str(isbn) == "9780451524935"


def test_valid_isbn10_with_x_checkdigit():
    isbn = ISBN("0-306-40615-X")
    assert str(isbn) == "030640615X"


@pytest.mark.parametrize("bad_value", ["123", "not-an-isbn", "97804515249355", ""])
def test_invalid_isbn_raises(bad_value):
    with pytest.raises(InvalidISBNError):
        ISBN(bad_value)
