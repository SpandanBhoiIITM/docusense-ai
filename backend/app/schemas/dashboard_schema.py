from pydantic import BaseModel


class DashboardCountsResponse(BaseModel):
    total: int
    pending: int
    processing: int
    completed: int
    failed: int
    needs_review: int


class CategoryBreakdownItem(BaseModel):
    category: str
    count: int


class DashboardSummaryResponse(BaseModel):
    counts: DashboardCountsResponse
    category_breakdown: list[CategoryBreakdownItem]
