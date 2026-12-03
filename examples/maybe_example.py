"""Maybe: look up nested data without checking for None at every step."""

from binds import Just, Maybe, Nothing

USERS = {1: "ana", 2: "marko"}
EMAILS = {"ana": "ana@example.com"}


def find[K, V](table: dict[K, V], key: K) -> Maybe[V]:
    return Just(table[key]) if key in table else Nothing()


def email_domain(user_id: int) -> Maybe[str]:
    return (
        find(USERS, user_id)
        .bind(lambda name: find(EMAILS, name))
        .map(lambda email: email.split("@")[1])
    )


if __name__ == "__main__":
    print(email_domain(1))                       # Just(value='example.com')
    print(email_domain(2))                       # Nothing()  (no email)
    print(email_domain(3))                       # Nothing()  (no user)
    print(email_domain(3).or_else("unknown"))    # unknown
