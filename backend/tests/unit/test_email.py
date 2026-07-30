import pytest

from app.domain.exceptions import InvalidEmailError
from app.domain.value_objects.email import Email


def test_valid_email_is_normalized_lowercase():
    email = Email("  User@Example.COM ")
    assert str(email) == "user@example.com"


@pytest.mark.parametrize("bad_value", ["not-an-email", "missing-at.com", "user@", "@example.com"])
def test_invalid_email_raises(bad_value):
    with pytest.raises(InvalidEmailError):
        Email(bad_value)
