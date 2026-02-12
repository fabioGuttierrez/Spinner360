from abc import ABC, abstractmethod

from app.models.schemas import GoproConnectRequest, GoproOperationResult, GoproScanResult, GoproStatus


class GoProAdapter(ABC):
    @abstractmethod
    def scan(self) -> GoproScanResult:
        raise NotImplementedError

    @abstractmethod
    def connect(self, payload: GoproConnectRequest) -> GoproOperationResult:
        raise NotImplementedError

    @abstractmethod
    def status(self) -> GoproStatus:
        raise NotImplementedError

    @abstractmethod
    def start_record(self) -> GoproOperationResult:
        raise NotImplementedError

    @abstractmethod
    def stop_record(self) -> GoproOperationResult:
        raise NotImplementedError
