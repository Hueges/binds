from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

from binds.abstractions.monad import Monad

# See maybe.py for why `type: ignore[override]` is needed.


class Either[L, R](Monad[R]):
    """Either `Left(error)` or `Right(value)`.

    `map`, `apply` and `bind` work on `Right`; the first `Left` stops the chain.
    """

    @classmethod
    def pure[E, U](cls, value: U) -> 'Either[E, U]':
        return Right(value)

    @abstractmethod
    def bind[U](self, fn: Callable[[R], 'Either[L, U]']) -> 'Either[L, U]':  # type: ignore[override]
        ...

    @abstractmethod
    def fold[U](self, on_left: Callable[[L], U], on_right: Callable[[R], U]) -> U:
        """Handle both cases and return a plain value."""

    def map[U](self, fn: Callable[[R], U]) -> 'Either[L, U]':
        return self.bind(lambda value: Right(fn(value)))

    def apply[U, V](  # type: ignore[override]
        self: 'Either[L, Callable[[U], V]]',
        value: 'Either[L, U]',
    ) -> 'Either[L, V]':
        return self.bind(lambda fn: value.map(fn))


@dataclass(frozen=True)
class Left[L, R](Either[L, R]):
    error: L

    def bind[U](self, fn: Callable[[R], Either[L, U]]) -> Either[L, U]:  # type: ignore[override]
        return Left(self.error)

    def fold[U](self, on_left: Callable[[L], U], on_right: Callable[[R], U]) -> U:
        return on_left(self.error)


@dataclass(frozen=True)
class Right[L, R](Either[L, R]):
    value: R

    def bind[U](self, fn: Callable[[R], Either[L, U]]) -> Either[L, U]:  # type: ignore[override]
        return fn(self.value)

    def fold[U](self, on_left: Callable[[L], U], on_right: Callable[[R], U]) -> U:
        return on_right(self.value)
