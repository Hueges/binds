import pytest

from binds import Either, Left, Right

add = lambda x: x + 10
double = lambda x: x * 2
compose = lambda f: lambda g: lambda x: f(g(x))

# One function that always succeeds and one that can fail.
f = lambda x: Right(x + 10)
g = lambda x: Right(x * 2) if x > 12 else Left(f"{x} is too small")

values = pytest.mark.parametrize("m", [Right(5), Right(1), Left("error")])
functions = pytest.mark.parametrize("u", [Right(add), Left("no function")])


@values
def test_functor_laws(m):
    assert m.map(lambda x: x) == m
    assert m.map(add).map(double) == m.map(lambda x: double(add(x)))


@values
@functions
def test_applicative_laws(m, u):
    v = Right(double)
    assert Either.pure(lambda x: x).apply(m) == m
    assert Either.pure(add).apply(Either.pure(5)) == Either.pure(add(5))
    assert u.apply(Either.pure(5)) == Either.pure(lambda fn: fn(5)).apply(u)
    assert Either.pure(compose).apply(u).apply(v).apply(m) == u.apply(v.apply(m))


@pytest.mark.parametrize("x", [1, 5])
@pytest.mark.parametrize("fn", [f, g])
def test_monad_left_identity(x, fn):
    assert Either.pure(x).bind(fn) == fn(x)


@values
def test_monad_right_identity(m):
    assert m.bind(Either.pure) == m


@values
def test_monad_associativity(m):
    assert m.bind(f).bind(g) == m.bind(lambda x: f(x).bind(g))
    assert m.bind(g).bind(f) == m.bind(lambda x: g(x).bind(f))


def test_first_left_wins():
    assert Left("first").bind(lambda _: Left("second")) == Left("first")
    assert Left("first").apply(Left("second")) == Left("first")


def test_left_and_right_with_same_content_differ():
    assert Left(5) != Right(5)


def test_fold():
    assert Right(5).fold(lambda e: f"error: {e}", lambda v: f"value: {v}") == "value: 5"
    assert Left("x").fold(lambda e: f"error: {e}", lambda v: f"value: {v}") == "error: x"
