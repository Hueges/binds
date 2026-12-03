import pytest

from binds import State

add = lambda x: x + 10
double = lambda x: x * 2
compose = lambda f: lambda g: lambda x: f(g(x))

# Both functions read and change the state, so the laws also check its order.
f = lambda x: State(lambda s: (x + s, s + 1))
g = lambda x: State(lambda s: (x * s, s * 3))

m = State(lambda s: (s + 5, s * 2))


def assert_same(left, right):
    """Functions can't be compared, so compare results for several initial states."""
    for state in [-3, 0, 1, 7]:
        assert left.run(state) == right.run(state)


def test_functor_laws():
    assert_same(m.map(lambda x: x), m)
    assert_same(m.map(add).map(double), m.map(lambda x: double(add(x))))


def test_applicative_laws():
    u = State(lambda s: (add, s + 1))
    v = State(lambda s: (double, s * 3))

    assert_same(State.pure(lambda x: x).apply(m), m)
    assert_same(State.pure(add).apply(State.pure(5)), State.pure(add(5)))
    assert_same(u.apply(State.pure(5)), State.pure(lambda fn: fn(5)).apply(u))
    assert_same(
        State.pure(compose).apply(u).apply(v).apply(m),
        u.apply(v.apply(m)),
    )


@pytest.mark.parametrize("fn", [f, g])
def test_monad_left_identity(fn):
    assert_same(State.pure(5).bind(fn), fn(5))


def test_monad_right_identity():
    assert_same(m.bind(State.pure), m)


def test_monad_associativity():
    assert_same(m.bind(f).bind(g), m.bind(lambda x: f(x).bind(g)))


def test_get_put_modify():
    assert State.get().run(1) == (1, 1)
    assert State.put(9).run(1) == (None, 9)
    assert State.modify(add).run(1) == (None, 11)


def test_nothing_runs_before_run():
    calls = []
    program = State.modify(lambda s: calls.append(s) or s).bind(lambda _: State.get())
    assert calls == []
    program.run(1)
    assert calls == [1]
