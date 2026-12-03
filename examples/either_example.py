"""Either: validate input and keep the reason for the failure."""

from binds import Either, Left, Right


def parse_int(text: str) -> Either[str, int]:
    try:
        return Right(int(text))
    except ValueError:
        return Left(f"{text!r} is not a number")


def check_age(age: int) -> Either[str, int]:
    return Right(age) if 0 <= age <= 150 else Left(f"{age} is not a valid age")


def describe(text: str) -> str:
    return (
        parse_int(text)
        .bind(check_age)
        .map(lambda age: age + 1)
        .fold(
            lambda error: f"Error: {error}",
            lambda age: f"Next year you will be {age}",
        )
    )


if __name__ == "__main__":
    print(describe("29"))     # Next year you will be 30
    print(describe("abc"))    # Error: 'abc' is not a number
    print(describe("200"))    # Error: 200 is not a valid age
