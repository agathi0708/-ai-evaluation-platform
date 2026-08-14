from pydantic import BaseModel


class PromptRequest(BaseModel):
    prompt: str


class EvaluationResponse(BaseModel):
    id: int
    prompt: str
    llm_response: str
    accuracy: int
    relevance: int
    completeness: int
    overall_score: int
    safety: str
    response_time: float

    class Config:
        from_attributes = True