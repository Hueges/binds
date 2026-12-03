"""State: a stack without mutation. Each step passes the new stack to the next."""

from binds import State

type Stack = tuple[int, ...]


def push(value: int) -> State[Stack, None]:
    return State.modify(lambda stack: (*stack, value))


def pop() -> State[Stack, int]:
    return State(lambda stack: (stack[-1], stack[:-1]))


def add() -> State[Stack, None]:
    """Replace the top two numbers with their sum."""
    return pop().bind(lambda a: pop().bind(lambda b: push(a + b)))


program = push(3).bind(lambda _: push(4)).bind(lambda _: add()).bind(lambda _: pop())


if __name__ == "__main__":
    print(program.run(()))        # (7, ())
    print(program.run((1, 2)))    # (7, (1, 2))
