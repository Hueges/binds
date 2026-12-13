# binds

Functional programming abstractions for Python — typed, dependency-free, and law-tested.

> **Status:** early development (0.3.0). The API may change.

## Requirements

Python 3.12+ (uses PEP 695 generic syntax).

## Installation

```bash
pip install binds
```

For development:

```bash
git clone https://github.com/Hueges/binds.git
cd binds
pip install -e ".[dev]"
```

## Abstractions

| Abstraction   | Methods                 | Extends   |
|---------------|-------------------------|-----------|
| `Functor`     | `map(fn)`               | —         |
| `Applicative` | `pure(value)`, `apply(value)` | `Functor` |
| `Monad`       | `bind(fn)`              | `Applicative` |

## Monads

| Monad          | Constructors              | Use it for |
|----------------|---------------------------|------------|
| `Maybe[T]`     | `Just(value)`, `Nothing()` | a value that may be missing |
| `Either[L, R]` | `Left(error)`, `Right(value)` | a result or the reason it failed |
| `State[S, A]`  | `State(fn)`, `State.get()`, `State.put(s)`, `State.modify(fn)` | passing state through steps without mutation |
| `Writer[W, A]` | `Writer(value, log)`, `Writer.tell(...)` | a result together with a log |
| `Reader[R, A]` | `Reader(fn)`, `Reader.ask()`, `reader.local(fn)` | reading a shared environment (config, dependencies) without passing it by hand |

```python
from binds import Either, Left, Right


def parse_int(text: str) -> Either[str, int]:
    try:
        return Right(int(text))
    except ValueError:
        return Left(f"{text!r} is not a number")


parse_int("20").map(lambda x: x + 1)     # Right(value=21)
parse_int("abc").map(lambda x: x + 1)    # Left(error="'abc' is not a number")
```

Runnable examples for each monad are in [`examples/`](https://github.com/Hueges/binds/tree/main/examples).

## Writing your own

Implement an abstraction by subclassing it:

```python
from collections.abc import Callable
from binds import Applicative


class Box[T](Applicative[T]):
    def __init__(self, value: T) -> None:
        self.value = value

    @classmethod
    def pure[U](cls, value: U) -> "Box[U]":
        return cls(value)

    def map[U](self, fn: Callable[[T], U]) -> "Box[U]":
        return Box(fn(self.value))

    def apply[U, V](self: "Box[Callable[[U], V]]", value: "Box[U]") -> "Box[V]":
        return Box(self.value(value.value))


Box(5).map(lambda x: x + 1).value                       # 6
Box.pure(lambda x: x * 2).apply(Box(21)).value          # 42
```

Note that `apply` is called on the container holding the **function**, with the container holding the **argument**.

Everything public is importable from the top-level package (`from binds import Monad, Maybe, Just`).
Internal module paths such as `binds.abstractions.functor` may change between versions.

## Laws

Implementations are expected to satisfy the standard laws, which the test suite checks:

- **Functor:** identity, composition
- **Applicative:** identity, homomorphism, interchange, composition
- **Monad:** left identity, right identity, associativity

## Development

```bash
pytest       # run tests
mypy src     # type-check
```

## License

MIT
