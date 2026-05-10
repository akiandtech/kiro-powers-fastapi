from dataclasses import dataclass

from fastapi import Query


@dataclass
class PaginationParams:
    skip: int = Query(default=0, ge=0, description="Number of records to skip")
    limit: int = Query(default=100, ge=1, le=1000, description="Max records to return")
