from dataclasses import dataclass

from src.shared_kernel.application.config import Config


@dataclass(frozen=True)
class UsersApplicationConfig(Config):
    admin_default_pass: str
    admin_default_email: str
