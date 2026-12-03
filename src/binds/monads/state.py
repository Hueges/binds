from collections.abc import Callable

from binds.abstractions.monad import Monad

# See maybe.py for why `type: ignore[override]` is needed.


class State[S, A](Monad[A]):
    """A computation that reads and updates a state of type `S` and returns an `A`.

    It wraps a function `state -> (value, new_state)`. Nothing happens until `run`.
    """

    def __init__(self, step: Callable[[S], tuple[A, S]]) -> None:
        self._step = step

    def run(self, state: S) -> tuple[A, S]:
        """Run from an initial state and return `(value, final_state)`."""
        return self._step(state)

    @classmethod
    def pure[X, U](cls, value: U) -> 'State[X, U]':
        return State(lambda state: (value, state))

    @staticmethod
    def get[X]() -> 'State[X, X]':
        """Return the current state as the value."""
        return State(lambda state: (state, state))

    @staticmethod
    def put[X](new_state: X) -> 'State[X, None]':
        """Replace the state."""
        return State(lambda _: (None, new_state))

    @staticmethod
    def modify[X](fn: Callable[[X], X]) -> 'State[X, None]':
        """Update the state with a function."""
        return State(lambda state: (None, fn(state)))

    def bind[B](self, fn: Callable[[A], 'State[S, B]']) -> 'State[S, B]':  # type: ignore[override]
        def step(state: S) -> tuple[B, S]:
            value, new_state = self.run(state)
            return fn(value).run(new_state)

        return State(step)

    def map[B](self, fn: Callable[[A], B]) -> 'State[S, B]':
        return self.bind(lambda value: State.pure(fn(value)))

    def apply[U, V](  # type: ignore[override]
        self: 'State[S, Callable[[U], V]]',
        value: 'State[S, U]',
    ) -> 'State[S, V]':
        return self.bind(lambda fn: value.map(fn))
