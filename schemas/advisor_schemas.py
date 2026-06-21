from pydantic import BaseModel, Field


class AdvisorRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=500,
        examples=["How can I reduce my carbon footprint this year?"],
    )
