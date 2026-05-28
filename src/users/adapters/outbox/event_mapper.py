from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.users.adapters.outbox.event_schemas.permissions_actualized import PermissionsActualizedOutboxEventSchema
from src.users.domain.events.permissions_actualized import PermissionsActualizedDomainEvent


event_mapper = EventMapper()
event_mapper.register_event(
    event=PermissionsActualizedDomainEvent,
    schemas=[PermissionsActualizedOutboxEventSchema],
)
