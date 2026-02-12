from app.hardware.gopro.adapter import GoProAdapter
from app.models.schemas import GoproConnectRequest, GoproOperationResult, GoproScanResult, GoproStatus


class FallbackAdapter(GoProAdapter):
    def scan(self) -> GoproScanResult:
        return GoproScanResult(status=self.status(), devices=[], ok=False)

    def connect(self, payload: GoproConnectRequest) -> GoproOperationResult:
        return GoproOperationResult(ok=False, message="no_adapter")

    def status(self) -> GoproStatus:
        return GoproStatus(connected=False, model="unknown", firmware="unknown")

    def start_record(self) -> GoproOperationResult:
        return GoproOperationResult(ok=False, message="no_adapter")

    def stop_record(self) -> GoproOperationResult:
        return GoproOperationResult(ok=False, message="no_adapter")
