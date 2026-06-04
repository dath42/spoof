from src.shared_kernel.domain.exceptions import NotFoundException, RepoException


class DigitalProfileBadRequestError(RepoException):
    pass


class UserNotFoundException(NotFoundException):
    pass
