from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class DomainEvent:
    def to_dict(self):
        return asdict(self)
