"""Example property-based tests using Hypothesis"""
import pytest
from hypothesis import given, strategies as st


@pytest.mark.property
@given(st.integers(), st.integers())
def test_addition_commutative(a: int, b: int):
    """Property: Addition is commutative - a + b = b + a"""
    assert a + b == b + a


@pytest.mark.property
@given(st.text(), st.text())
def test_string_concatenation_length(s1: str, s2: str):
    """Property: Length of concatenated strings equals sum of individual lengths"""
    result = s1 + s2
    assert len(result) == len(s1) + len(s2)


@pytest.mark.property
@given(st.lists(st.integers()))
def test_list_reverse_twice_is_identity(lst: list):
    """Property: Reversing a list twice returns the original list"""
    assert list(reversed(list(reversed(lst)))) == lst
