from dataclasses import dataclass


@dataclass(frozen=True)
class Argument:
    pass


@dataclass(frozen=True)
class CreateArgument(Argument):
    pass


@dataclass(frozen=True)
class ToDomainArgument(Argument):
    pass
