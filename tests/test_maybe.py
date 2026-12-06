import pytest

from binds import Just, Maybe, Nothing

add = lambda x: x + 10
double = lambda x: x * 2
compose = lambda f: lambda g: lambda x: f(g(x))

# One function that always succeeds and one that can fail.
f = lambda x: Just(x + 10)
g = lambda x: Just(x * 2) if x > 12 else Nothing()

values = pytest.mark.parametrize("m", [Just(5), Just(1), Nothing()])
functions = pytest.mark.parametrize("u", [Just(add), Nothing()])


@values
def test_functor_laws(m):
    assert m.map(lambda x: x) == m
    assert m.map(add).map(double) == m.map(lambda x: double(add(x)))


@values
@functions
def test_applicative_laws(m, u):
    v = Just(double)
    assert Maybe.pure(lambda x: x).apply(m) == m
    assert Maybe.pure(add).apply(Maybe.pure(5)) == Maybe.pure(add(5))
    assert u.apply(Maybe.pure(5)) == Maybe.pure(lambda fn: fn(5)).apply(u)
    assert Maybe.pure(compose).apply(u).apply(v).apply(m) == u.apply(v.apply(m))


@pytest.mark.parametrize("x", [1, 5])
@pytest.mark.parametrize("fn", [f, g])
def test_monad_left_identity(x, fn):
    assert Maybe.pure(x).bind(fn) == fn(x)


@values
def test_monad_right_identity(m):
    assert m.bind(Maybe.pure) == m


@values
def test_monad_associativity(m):
    assert m.bind(f).bind(g) == m.bind(lambda x: f(x).bind(g))
    assert m.bind(g).bind(f) == m.bind(lambda x: g(x).bind(f))


def test_nothing_skips_the_rest_of_the_chain():
    calls = []
    assert Nothing().bind(lambda x: calls.append(x)) == Nothing()
    assert calls == []


def test_just_none_is_not_nothing():
    assert Just(None) != Nothing()


def test_or_else():
    assert Just(5).or_else(0) == 5
    assert Nothing().or_else(0) == 0


is_big = lambda x: x > 3


@pytest.mark.parametrize(
    "m, expected",
    [
        (Just(4), Just(4)),        # predicate holds: the value stays
        (Just(2), Nothing()),      # predicate fails: Nothing
        (Nothing(), Nothing()),    # nothing to check
    ],
)
def test_filter(m, expected):
    assert m.filter(is_big) == expected


def test_filter_does_not_call_predicate_on_nothing():
    calls = []
    Nothing().filter(lambda x: calls.append(x) or True)
    assert calls == []


def test_filter_keeps_falsy_values():
    # Only the predicate decides, not whether the value itself is truthy.
    assert Just(0).filter(lambda x: x == 0) == Just(0)


@values
def test_filter_with_always_true_changes_nothing(m):
    assert m.filter(lambda x: True) == m
