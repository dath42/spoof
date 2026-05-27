from src.api.fastapi_application import FastAPIApplication
from src.app_pool import AppPool
from src.config import settings
from src.shared_kernel.adapters.logger import get_json_logger


app_pool = AppPool(logger=get_json_logger())
fastapi_app = FastAPIApplication(
    app_pool=app_pool,
    title=settings.api.name,
    version=settings.api.version,
    description=settings.api.description,
    openapi_version=settings.api.openapi_version,
    allow_origins=settings.api.allow_origins,
    allow_methods=settings.api.allow_methods,
    allow_headers=settings.api.allow_headers,
    allow_credentials=settings.api.allow_credentials,
    expose_headers=settings.api.expose_headers,
    api_root_path=settings.api.root_path,
).fastapi_app
