import pytest

from deps_unifier.domain.exceptions import IllegalArgument
from deps_unifier.domain.guards.attribute_name import AttributeName
from deps_unifier.domain.guards.checks import (
    MAX_LENGTH,
    ImmutableCheck,
    LengthCheck,
    NoneCheck,
    TypeCheck,
)


def test_none_check():
    expected_message = "Attribute test_name for object object should be provided."

    check = NoneCheck()

    with pytest.raises(IllegalArgument) as excinfo:
        check.is_correct(object(), None, AttributeName("test_name"))

    assert str(excinfo.value) == expected_message


def test_type_check():
    expected_message = "Attribute test_name for object object should be str."

    check = TypeCheck(str)

    with pytest.raises(IllegalArgument) as excinfo:
        check.is_correct(object(), 123, AttributeName("test_name"))

    assert str(excinfo.value) == expected_message


def test_immutable_check():
    class TestClass:
        def __init__(self, test_attr):
            self._test_attr = test_attr

    test_obj = TestClass("test_message")

    expected_message = "Attribute test_attr for TestClass object cannot be changed."

    check = ImmutableCheck()

    with pytest.raises(IllegalArgument) as excinfo:
        check.is_correct(test_obj, 123, AttributeName("test_attr"))

    assert str(excinfo.value) == expected_message


def test_lenth_check():
    expected_message = f"Attribute test_name for object object cannot be more than {MAX_LENGTH} symblos."

    check = LengthCheck()

    with pytest.raises(IllegalArgument) as excinfo:
        check.is_correct(object(), f"{'big_'*40}", AttributeName("test_name"))

    assert str(excinfo.value) == expected_message
