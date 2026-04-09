from typing import Any


def truncate_values(
    data: str | int | float | bytes | list[Any] | dict[str, Any],
    max_value_len: int,
) -> str | int | float | bytes | list[Any] | dict[str, Any]:
    if isinstance(data, dict):
        return {key: truncate_values(value, max_value_len) for key, value in data.items()}
    if isinstance(data, list):
        return [truncate_values(item, max_value_len) for item in data]

    if isinstance(data, (str, bytes, bytearray)) and len(data) > max_value_len:
        return f'{data[:max_value_len]}...'
    return data
