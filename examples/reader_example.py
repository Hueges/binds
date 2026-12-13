"""Reader: passing configuration and dependencies without threading them by hand.

Without Reader, every function that needs the config takes it as a parameter,
even if it only passes it on to the next one. With Reader, the functions just
describe what they need, and the config is given once, at the end, to `run`.

The same program can then run against production or a test setup.
"""

from collections.abc import Callable
from dataclasses import dataclass

from binds import Reader


@dataclass(frozen=True)
class Config:
    greeting: str
    shout: bool
    lookup_user: Callable[[int], str]   # a dependency, e.g. a database call


type App[A] = Reader[Config, A]


def find_user(user_id: int) -> App[str]:
    return Reader(lambda config: config.lookup_user(user_id))


def greet(name: str) -> App[str]:
    def build(config: Config) -> str:
        text = f"{config.greeting}, {name}!"
        return text.upper() if config.shout else text

    return Reader(build)


def welcome(user_id: int) -> App[str]:
    """Never sees the config itself: find_user and greet read what they need."""
    return find_user(user_id).bind(greet)


def quietly[A](program: App[A]) -> App[A]:
    """Run a part of the program with shouting turned off."""
    return program.local(lambda config: Config(config.greeting, False, config.lookup_user))


production = Config(
    greeting="Welcome back",
    shout=True,
    lookup_user=lambda user_id: {1: "Ana", 2: "Marko"}.get(user_id, "guest"),
)
testing = Config(greeting="Hi", shout=False, lookup_user=lambda user_id: f"user{user_id}")


if __name__ == "__main__":
    program = welcome(1)

    print(program.run(production))            # WELCOME BACK, ANA!
    print(program.run(testing))               # Hi, user1!
    print(quietly(program).run(production))   # Welcome back, Ana!
