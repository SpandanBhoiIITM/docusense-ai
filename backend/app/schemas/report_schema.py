import uuid
from datetime import date, datetime
from pydantic import BaseModel


class GenerateReportRequest(BaseModel):
    report_type: str  # daily | monthly
    file_format: str  # pdf | xlsx
    date_range_start: date
    date_range_end: date


class ReportResponse(BaseModel):
    id: uuid.UUID
    report_type: str
    file_format: str
    date_range_start: date | None
    date_range_end: date | None
    download_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
