from src.shared_kernel.application.abstract_action import AbstractQueryAction
from src.shared_kernel.application.query import Query


tariffication_actions_mapping: dict[type[Query], type[AbstractQueryAction]] = {}
