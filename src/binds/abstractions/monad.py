from abc import ABC, abstractmethod
from collections.abc import Callable

from binds.abstractions.applicative import Applicative


class Monad[T](Applicative[T], ABC):

    @abstractmethod
    def bind[U](self, fn: Callable[[T], 'Monad[U]']) -> 'Monad[U]':
        ...
