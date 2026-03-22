from typing import List
from pydantic import BaseModel


class ImportResultSchema(BaseModel):
    total_rows: int
    imported: int
    updated: int
    skipped: int
    errors: List[str]

    model_config = {"from_attributes": True}