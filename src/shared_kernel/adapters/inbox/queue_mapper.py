from src.shared_kernel.adapters.inbox.queue import QueueDefinition


class QueueMapper:
    """Контейнер для хранения определения очередей для конкретного домена"""

    mapping: dict[str, type[QueueDefinition]]

    def __init__(self):
        self.mapping = {}

    def register_queue(self, queue: type[QueueDefinition]) -> None:
        self.mapping[queue.get_name()] = queue

    def get_queue(self, action_name: str) -> type[QueueDefinition]:
        queue_definition = self.mapping.get(action_name, None)
        if not queue_definition:
            raise ValueError(f'Неизвестная очередь: {action_name}.')
        return queue_definition
