from pydantic import BaseModel


class UpdateResult(BaseModel):
    ok: bool
    message: str


def run_update() -> UpdateResult:
    return UpdateResult(ok=False, message="not_implemented")
