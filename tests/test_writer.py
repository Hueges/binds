import pickle

import pytest

from binds import Writer

add = lambda x: x + 10
double = lambda x: x * 2
compose = lambda f: lambda g: lambda x: f(g(x))

# Both functions write to the log, so the laws also check its order.
f = lambda x: Writer(x + 10, (f"add 10 to {x}",))
g = lambda x: Writer(x * 2, (f"double {x}",))

values = pytest.mark.parametrize("m", [Writer(5), Writer(1, ("start",)), Writer(3, ("a", "b"))])
functions = pytest.mark.parametrize("u", [Writer(add), Writer(add, ("got add",))])


@values
def test_functor_laws(m):
    assert m.map(lambda x: x) == m
    assert m.map(add).map(double) == m.map(lambda x: double(add(x)))


@values
@functions
def test_applicative_laws(m, u):
    v = Writer(double, ("got double",))

    assert Writer.pure(lambda x: x).apply(m) == m
    assert Writer.pure(add).apply(Writer.pure(5)) == Writer.pure(add(5))
    assert u.apply(Writer.pure(5)) == Writer.pure(lambda fn: fn(5)).apply(u)
    assert Writer.pure(compose).apply(u).apply(v).apply(m) == u.apply(v.apply(m))


@pytest.mark.parametrize("x", [0, 5])
@pytest.mark.parametrize("fn", [f, g])
def test_monad_left_identity(x, fn):
    assert Writer.pure(x).bind(fn) == fn(x)


@values
def test_monad_right_identity(m):
    assert m.bind(Writer.pure) == m


@values
def test_monad_associativity(m):
    assert m.bind(f).bind(g) == m.bind(lambda x: f(x).bind(g))


def test_pure_has_an_empty_log():
    assert Writer.pure(5).run() == (5, ())


def test_tell_adds_entries_without_a_value():
    assert Writer.tell("a", "b").run() == (None, ("a", "b"))


def test_bind_keeps_the_log_in_order():
    program = (
        Writer.tell("first")
        .bind(lambda _: Writer(1, ("second",)))
        .bind(lambda x: Writer.tell("third").map(lambda _: x + 1))
    )
    assert program.run() == (2, ("first", "second", "third"))


def test_map_does_not_touch_the_log():
    assert Writer(5, ("a",)).map(double) == Writer(10, ("a",))


def test_log_can_hold_any_type():
    assert Writer.tell(("query", 12), ("query", 30)).log == (("query", 12), ("query", 30))


def test_writer_is_immutable():
    with pytest.raises(AttributeError):
        Writer(1).log = ("changed",)  # type: ignore[misc]


def test_writer_survives_pickling():
    # Needed to send a Writer between processes (see examples/writer_example.py).
    w = Writer(5, ("a", "b"))
    assert pickle.loads(pickle.dumps(w)) == w
