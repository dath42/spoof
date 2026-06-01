from starlette import status

from src.shared_kernel.adapters.fastapi.exceptions.schemas import ExceptionResponse


HTTP_400_BAD_REQUEST = {'description': 'Ошибка в запросе', 'model': ExceptionResponse}
HTTP_401_UNAUTHORIZED = {'description': 'Неавторизованный запрос', 'model': ExceptionResponse}
HTTP_403_FORBIDDEN = {'description': 'Недостаточно прав', 'model': ExceptionResponse}
HTTP_404_NOT_FOUND = {'description': 'Объект не найден', 'model': ExceptionResponse}
HTTP_409_CONFLICT = {'description': 'Ошибка конфликта данных', 'model': ExceptionResponse}
HTTP_422_UNPROCESSABLE_CONTENT = {'description': 'Ошибка данных', 'model': ExceptionResponse}
HTTP_500_INTERNAL_SERVER_ERROR = {'description': 'Ошибка сервера', 'model': ExceptionResponse}


BASE_EXCEPTIONS_RESPONSES = {
    status.HTTP_400_BAD_REQUEST: HTTP_400_BAD_REQUEST,
    status.HTTP_401_UNAUTHORIZED: HTTP_401_UNAUTHORIZED,
    status.HTTP_403_FORBIDDEN: HTTP_403_FORBIDDEN,
    status.HTTP_422_UNPROCESSABLE_CONTENT: HTTP_422_UNPROCESSABLE_CONTENT,
    status.HTTP_500_INTERNAL_SERVER_ERROR: HTTP_500_INTERNAL_SERVER_ERROR,
}
