import pytest

from binds import Reader

add = lambda x: x + 10
double = lambda x: x * 2
compose = lambda f: lambda g: lambda x: f(g(x))

# Both functions read the environment, so the laws also check that it is passed on.
f = lambda x: Reader(lambda env: x + env)
g = lambda x: Reader(lambda env: x * env)

m = Reader(lambda env: env + 5)


def assert_same(left, right):
    """Functions can't be compared, so compare results for several environments."""
    for env in [-3, 0, 1, 7]:
        assert left.run(env) == right.run(env)


def test_functor_laws():
    assert_same(m.map(lambda x: x), m)
    assert_same(m.map(add).map(double), m.map(lambda x: double(add(x))))


def test_applicative_laws():
    u = Reader(lambda env: lambda x: x + env)
    v = Reader(lambda env: lambda x: x * env)

    assert_same(Reader.pure(lambda x: x).apply(m), m)
    assert_same(Reader.pure(add).apply(Reader.pure(5)), Reader.pure(add(5)))
    assert_same(u.apply(Reader.pure(5)), Reader.pure(lambda fn: fn(5)).apply(u))
    assert_same(
        Reader.pure(compose).apply(u).apply(v).apply(m),
        u.apply(v.apply(m)),
    )


@pytest.mark.parametrize("x", [0, 5])
@pytest.mark.parametrize("fn", [f, g])
def test_monad_left_identity(x, fn):
    assert_same(Reader.pure(x).bind(fn), fn(x))


def test_monad_right_identity():
    assert_same(m.bind(Reader.pure), m)


def test_monad_associativity():
    assert_same(m.bind(f).bind(g), m.bind(lambda x: f(x).bind(g)))


def test_pure_ignores_the_environment():
    assert Reader.pure(5).run("anything") == 5


def test_ask_returns_the_environment():
    assert Reader.ask().run({"name": "Ana"}) == {"name": "Ana"}


def test_bind_passes_the_same_environment_to_every_step():
    program = Reader.ask().bind(lambda a: Reader.ask().map(lambda b: (a, b)))
    assert program.run(7) == (7, 7)


def test_local_changes_the_environment_only_for_that_part():
    inner = Reader.ask().local(lambda env: env * 100)
    program = inner.bind(lambda changed: Reader.ask().map(lambda original: (changed, original)))
    assert program.run(2) == (200, 2)


def test_nothing_runs_until_run():
    calls = []
    program = Reader(lambda env: calls.append(env) or env).map(add)
    assert calls == []
    assert program.run(1) == 11
    assert calls == [1]


def test_reader_is_immutable():
    with pytest.raises(AttributeError):
        m.run = lambda env: env  # type: ignore[misc]
