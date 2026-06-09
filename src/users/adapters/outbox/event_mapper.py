from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.users.adapters.outbox.event_schemas.permissions_actualized import PermissionsActualizedOutboxEventSchema
from src.users.adapters.outbox.event_schemas.session_cleaned_up import SessionCleanedUpOutboxEventSchema
from src.users.adapters.outbox.event_schemas.user_created import UserCreatedOutboxEventSchema
from src.users.adapters.outbox.event_schemas.user_logged_in import UserLoggedInOutboxEventSchema
from src.users.adapters.outbox.event_schemas.user_logged_out import UserLoggedOutOutboxEventSchema
from src.users.adapters.outbox.event_schemas.user_token_refreshed import UserTokenRefreshedOutboxEventSchema
from src.users.domain.events.permissions_actualized import PermissionsActualizedDomainEvent
from src.users.domain.events.session_cleaned_up import SessionCleanedUpDomainEvent
from src.users.domain.events.user_created import UserCreatedDomainEvent
from src.users.domain.events.user_logged_in import UserLoggedInDomainEvent
from src.users.domain.events.user_logged_out import UserLoggedOutDomainEvent
from src.users.domain.events.user_token_refreshed import UserTokenRefreshedDomainEvent


event_mapper = EventMapper()
event_mapper.register_event(
    event=PermissionsActualizedDomainEvent,
    schemas=[PermissionsActualizedOutboxEventSchema],
)
event_mapper.register_event(
    event=UserCreatedDomainEvent,
    schemas=[UserCreatedOutboxEventSchema],
)
event_mapper.register_event(
    event=UserLoggedInDomainEvent,
    schemas=[UserLoggedInOutboxEventSchema],
)
event_mapper.register_event(
    event=UserTokenRefreshedDomainEvent,
    schemas=[UserTokenRefreshedOutboxEventSchema],
)
event_mapper.register_event(
    event=UserLoggedOutDomainEvent,
    schemas=[UserLoggedOutOutboxEventSchema],
)
event_mapper.register_event(
    event=SessionCleanedUpDomainEvent,
    schemas=[SessionCleanedUpOutboxEventSchema],
)
