from abc import abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

from binds.abstractions.monad import Monad

# `apply` and `bind` only accept another Maybe, which is narrower than what Monad
# declares. Python has no higher-kinded types to express that, hence the
# `type: ignore[override]` comments. Callers still get precise types.


class Maybe[T](Monad[T]):
    """A value that may be missing: either `Just(value)` or `Nothing()`."""

    @classmethod
    def pure[U](cls, value: U) -> 'Maybe[U]':
        return Just(value)

    @abstractmethod
    def bind[U](self, fn: Callable[[T], 'Maybe[U]']) -> 'Maybe[U]':  # type: ignore[override]
        ...

    @abstractmethod
    def or_else(self, default: T) -> T:
        """Return the value, or `default` if there is none."""

    def map[U](self, fn: Callable[[T], U]) -> 'Maybe[U]':
        return self.bind(lambda value: Just(fn(value)))

    def apply[U, V](  # type: ignore[override]
        self: 'Maybe[Callable[[U], V]]',
        value: 'Maybe[U]',
    ) -> 'Maybe[V]':
        return self.bind(lambda fn: value.map(fn))

    @abstractmethod
    def filter(self, predicate: Callable[[T], bool]) -> 'Maybe[T]':
        """Keep the value only if `predicate` holds, otherwise return `Nothing()`."""


@dataclass(frozen=True)
class Just[T](Maybe[T]):
    value: T

    def bind[U](self, fn: Callable[[T], Maybe[U]]) -> Maybe[U]:  # type: ignore[override]
        return fn(self.value)

    def or_else(self, default: T) -> T:
        return self.value

    def filter(self, predicate: Callable[[T], bool]) -> 'Maybe[T]':
        return self if predicate(self.value) else Nothing()


@dataclass(frozen=True)
class Nothing[T](Maybe[T]):

    def bind[U](self, fn: Callable[[T], Maybe[U]]) -> Maybe[U]:  # type: ignore[override]
        return Nothing()

    def or_else(self, default: T) -> T:
        return default

    def filter(self, predicate: Callable[[T], bool]) -> 'Maybe[T]':
        return self
