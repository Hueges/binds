from collections.abc import Callable

from binds import Monad


class Box[T](Monad[T]):

    def __init__(self, value: T) -> None:
        self.value = value

    @classmethod
    def pure[U](cls, value: U) -> 'Box[U]':
        return Box(value)

    def map[U](self, fn: Callable[[T], U]) -> 'Box[U]':
        return Box(fn(self.value))

    def apply[U, V](self: 'Box[Callable[[U], V]]', value: 'Box[U]') -> 'Box[V]':
        return Box(self.value(value.value))

    def bind[U](self, fn: Callable[[T], 'Box[U]']) -> 'Box[U]':
        return fn(self.value)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Box):
            return NotImplemented
        return self.value == other.value


f = lambda x: Box(x + 10)
g = lambda x: Box(x * 2)


def test_monad_left_identity():
    assert Box.pure(5).bind(f) == f(5)


def test_monad_right_identity():
    m = Box(5)
    assert m.bind(Box.pure) == m


def test_monad_associativity():
    m = Box(5)
    assert m.bind(f).bind(g) == m.bind(lambda x: f(x).bind(g))
