from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.users.adapters.outbox.event_schemas.permissions_actualized import PermissionsActualizedOutboxEventSchema
from src.users.adapters.outbox.event_schemas.user_created import UserCreatedOutboxEventSchema
from src.users.domain.events.permissions_actualized import PermissionsActualizedDomainEvent
from src.users.domain.events.user_created import UserCreatedDomainEvent


event_mapper = EventMapper()
event_mapper.register_event(
    event=PermissionsActualizedDomainEvent,
    schemas=[PermissionsActualizedOutboxEventSchema],
)
event_mapper.register_event(
    event=UserCreatedDomainEvent,
    schemas=[UserCreatedOutboxEventSchema],
)
