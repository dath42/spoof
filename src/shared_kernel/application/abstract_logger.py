from abc import ABC, abstractmethod


class AbstractLogger(ABC):
    @abstractmethod
    def debug(self, msg, *args, **kwargs):
        raise NotImplementedError()

    @abstractmethod
    def info(self, msg, *args, **kwargs):
        raise NotImplementedError()

    @abstractmethod
    def warning(self, msg, *args, **kwargs):
        raise NotImplementedError()

    @abstractmethod
    def error(self, msg, *args, **kwargs):
        raise NotImplementedError()

    @abstractmethod
    def exception(self, msg, *args, exc_info=True, **kwargs):
        raise NotImplementedError()


class StubLogger(AbstractLogger):
    def debug(self, msg, *args, **kwargs):
        pass

    def info(self, msg, *args, **kwargs):
        pass

    def warning(self, msg, *args, **kwargs):
        pass

    def error(self, msg, *args, **kwargs):
        pass

    def exception(self, msg, *args, exc_info=True, **kwargs):
        pass
