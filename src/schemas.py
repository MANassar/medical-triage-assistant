from pydantic import BaseModel, Field
from typing import Optional


class TriageResult(BaseModel):
    category: str = Field(description="Message category")
    urgency: str = Field(description="Urgency level: low, medium, or high")
    patient_name: Optional[str] = Field(default=None, description="Patient name if mentioned")
    callback_number: Optional[str] = Field(default=None, description="Phone number if mentioned")
    requested_action: str = Field(description="What the sender wants")
    summary_for_staff: str = Field(description="Short structured summary for practice staff")
    draft_reply: str = Field(description="A polite draft reply for staff to send")
    confidence: float = Field(description="Confidence score between 0 and 1")
    human_review_required: bool = Field(description="Whether staff must review before action")
    review_reason: Optional[str] = Field(default=None, description="Reason review is required")