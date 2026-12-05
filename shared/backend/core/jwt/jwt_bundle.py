from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class JwtBundle[T]:
    raw: str
    payload: T

    @property
    def p(self) -> T:
        return self.payload
