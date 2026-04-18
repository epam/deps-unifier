import pytest

from deps_unifier.domain.exceptions import IllegalArgument
from deps_unifier.domain.guards import Guard, LengthCheck
from deps_unifier.domain.guards.checks import MAX_LENGTH


def test_validator_default_checks_none():
    expected_message = "Attribute test_attr for object object should be provided."

    validator = Guard(int)
    validator.__set_name__(object(), "test_attr")

    with pytest.raises(IllegalArgument) as excinfo:
        validator.validate(object(), None)

    assert str(excinfo.value) == expected_message


def test_validator_default_checks_type():
    expected_message = "Attribute test_attr for object object should be int."

    validator = Guard(int)
    validator.__set_name__(object(), "test_attr")

    with pytest.raises(IllegalArgument) as excinfo:
        validator.validate(object(), "1")

    assert str(excinfo.value) == expected_message


def test_validator_additional_check():
    expected_message = f"Attribute test_attr for object object cannot be more than {MAX_LENGTH} symblos."

    validator = Guard(str, LengthCheck())
    validator.__set_name__(object(), f"test_attr")

    with pytest.raises(IllegalArgument) as excinfo:
        validator.validate(object(), f"{'Bar'*55}")

    assert str(excinfo.value) == expected_message
