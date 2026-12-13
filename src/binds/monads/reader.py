from collections.abc import Callable
from dataclasses import dataclass

from binds.abstractions.monad import Monad

# See maybe.py for why `type: ignore[override]` is needed.


@dataclass(frozen=True)
class Reader[R, A](Monad[A]):
    """A computation that reads a shared environment of type `R` and returns an `A`.

    Nothing happens until `run` is called with the environment.
    """

    run: Callable[[R], A]

    @classmethod
    def pure[X, U](cls, value: U) -> 'Reader[X, U]':
        return Reader(lambda _: value)

    @staticmethod
    def ask[X]() -> 'Reader[X, X]':
        """Return the environment itself."""
        return Reader(lambda env: env)

    def local(self, fn: Callable[[R], R]) -> 'Reader[R, A]':
        """Run with an environment changed by `fn`, only for this computation."""
        return Reader(lambda env: self.run(fn(env)))

    def map[B](self, fn: Callable[[A], B]) -> 'Reader[R, B]':
        return Reader(lambda env: fn(self.run(env)))

    def bind[B](self, fn: Callable[[A], 'Reader[R, B]']) -> 'Reader[R, B]':  # type: ignore[override]
        return Reader(lambda env: fn(self.run(env)).run(env))

    def apply[U, V](  # type: ignore[override]
        self: 'Reader[R, Callable[[U], V]]',
        value: 'Reader[R, U]',
    ) -> 'Reader[R, V]':
        return self.bind(lambda fn: value.map(fn))
