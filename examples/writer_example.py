"""Writer: logging from several processes without shared state.

The usual approach gives every worker a shared list (through a Manager) and a Lock,
and each worker appends its log lines to it. That needs locking, and the order of
the lines depends on which process happened to run first.

With Writer, each worker only returns its result together with its own log.
Nothing is shared. The main process joins the logs with `bind`, in the same
order as the inputs, so the output is the same on every run.
"""

from concurrent.futures import ProcessPoolExecutor
from functools import reduce

from binds import Writer

type Log = Writer[str, int]


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, int(n**0.5) + 1))


def count_primes(bounds: tuple[int, int]) -> Log:
    """Runs in a worker process. It writes only to its own log."""
    start, end = bounds
    count = sum(1 for n in range(start, end) if is_prime(n))
    return Writer.tell(f"[{start}, {end}): {count} primes").map(lambda _: count)


def add_up(total: Log, part: Log) -> Log:
    """Join two results: add the counts and keep both logs, in order."""
    return total.bind(lambda a: part.map(lambda b: a + b))


def main() -> None:
    chunks = [(start, start + 25_000) for start in range(0, 100_000, 25_000)]

    # `map` returns the results in input order, whichever process finishes first.
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(count_primes, chunks))

    start: Log = Writer.pure(0)
    total, log = reduce(add_up, results, start).run()

    for line in log:
        print(line)
    print("total:", total)


# Required with multiprocessing: on macOS and Windows every worker imports this
# file, and without this check each one would start its own pool.
if __name__ == "__main__":
    main()
