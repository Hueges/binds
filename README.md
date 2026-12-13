# binds

Functional programming abstractions for Python — typed, dependency-free, and law-tested.

> **Status:** early development (0.4.0). The API may change.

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

`map` changes the value inside. `bind` chains a step that returns the same kind of monad,
so the whole chain stops at the first `Nothing` or `Left`, or carries the state, log or environment along.

### Maybe: a value that may be missing

```python
from binds import Just, Maybe, Nothing

users = {1: {"name": "Ana", "email": "ana@example.com"}, 2: {"name": "Marko"}}


def find(table: dict, key) -> Maybe:
    return Just(table[key]) if key in table else Nothing()


def email_domain(user_id: int) -> Maybe[str]:
    return (
        find(users, user_id)
        .bind(lambda user: find(user, "email"))
        .map(lambda email: email.split("@")[1])
    )


email_domain(1)                       # Just(value='example.com')
email_domain(2)                       # Nothing()   (no email)
email_domain(3)                       # Nothing()   (no user)
email_domain(3).or_else("unknown")    # 'unknown'
Just(17).filter(lambda age: age >= 18)   # Nothing()
```

### Either: a result or the reason it failed

```python
from binds import Either, Left, Right


def parse_int(text: str) -> Either[str, int]:
    try:
        return Right(int(text))
    except ValueError:
        return Left(f"{text!r} is not a number")


def check_age(age: int) -> Either[str, int]:
    return Right(age) if 0 <= age <= 150 else Left(f"{age} is not a valid age")


parse_int("42").bind(check_age)     # Right(value=42)
parse_int("abc").bind(check_age)    # Left(error="'abc' is not a number")
parse_int("200").bind(check_age)    # Left(error='200 is not a valid age')

parse_int("abc").fold(lambda error: f"Error: {error}", lambda age: f"Age: {age}")
# "Error: 'abc' is not a number"
```

### State: passing state through steps without mutation

```python
from binds import State

type Stack = tuple[int, ...]


def push(value: int) -> State[Stack, None]:
    return State.modify(lambda stack: (*stack, value))


def pop() -> State[Stack, int]:
    return State(lambda stack: (stack[-1], stack[:-1]))


program = push(3).bind(lambda _: push(4)).bind(lambda _: pop())

program.run(())        # (4, (3,))     -> (value, final state)
program.run((1, 2))    # (4, (1, 2, 3))
```

Nothing runs until `run`, so the same program can start from any state.

### Writer: a result together with a log

```python
from binds import Writer


def half(x: int) -> Writer[str, int]:
    return Writer.tell(f"half of {x}").map(lambda _: x // 2)


def add(n: int):
    return lambda x: Writer(x + n, (f"added {n} to {x}",))


half(20).bind(add(3)).bind(half).run()
# (6, ('half of 20', 'added 3 to 10', 'half of 13'))
```

Each step returns its own log and `bind` joins them in order, so there is no shared list to append to.

### Reader: a shared environment without passing it by hand

```python
from binds import Reader

greeting = Reader.ask().map(lambda config: f"{config['greeting']}, {config['name']}!")
loud = greeting.map(str.upper)

greeting.run({"greeting": "Hello", "name": "Ana"})    # 'Hello, Ana!'
loud.run({"greeting": "Hi", "name": "Marko"})         # 'HI, MARKO!'

loud.local(lambda config: {**config, "name": "Ana"}).run({"greeting": "Hi", "name": "Marko"})
# 'HI, ANA!'
```

The functions only describe what they read. The environment is given once, to `run`,
so the same program works with a production config or a test one.

Longer runnable examples for each monad are in [`examples/`](https://github.com/Hueges/binds/tree/main/examples).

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
