from collections.abc import Callable
from dataclasses import dataclass

from binds.abstractions.monad import Monad

# See maybe.py for why `type: ignore[override]` is needed.


@dataclass(frozen=True)
class Writer[W, A](Monad[A]):
    """A value together with a log of entries of type `W`."""

    value: A
    log: tuple[W, ...] = ()

    def run(self) -> tuple[A, tuple[W, ...]]:
        """Return `(value, log)`."""
        return self.value, self.log

    @classmethod
    def pure[X, U](cls, value: U) -> 'Writer[X, U]':
        return Writer(value)

    @staticmethod
    def tell[X](*entries: X) -> 'Writer[X, None]':
        """Add entries to the log, with no value."""
        return Writer(None, entries)

    def map[B](self, fn: Callable[[A], B]) -> 'Writer[W, B]':
        return Writer(fn(self.value), self.log)

    def bind[B](self, fn: Callable[[A], 'Writer[W, B]']) -> 'Writer[W, B]':  # type: ignore[override]
        next_writer = fn(self.value)
        return Writer(next_writer.value, self.log + next_writer.log)

    def apply[U, V](  # type: ignore[override]
        self: 'Writer[W, Callable[[U], V]]',
        value: 'Writer[W, U]',
    ) -> 'Writer[W, V]':
        return self.bind(lambda fn: value.map(fn))
