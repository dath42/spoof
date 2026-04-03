from src.app_pool import AppPool
from src.rest_app import RESTApplication
from src.shared_kernel.adapters.logger import get_json_logger

default_app_pool = AppPool(logger=get_json_logger())
fastapi_app = RESTApplication(app_pool=default_app_pool).fastapi_app
