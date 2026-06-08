from src.api.web.users.application.actions.get_profile.action import GetUserProfileAction
from src.api.web.users.application.actions.get_profile.query import GetUserProfileQuery
from src.shared_kernel.application.abstract_action import AbstractQueryAction
from src.shared_kernel.application.query import Query


users_actions_mapping: dict[type[Query], type[AbstractQueryAction]] = {
    GetUserProfileQuery: GetUserProfileAction,
}
