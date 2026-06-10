from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.tariffication.adapters.inbox.queues import UserCreatedQueueDefinition


queue_mapper = QueueMapper()
queue_mapper.register_queue(UserCreatedQueueDefinition)
