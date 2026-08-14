from sqlalchemy.orm import Session
from app.database.models import Evaluation


def create_evaluation(
    db: Session,
    prompt: str,
    llm_response: str,
    accuracy: int,
    relevance: int,
    completeness: int,
    overall_score: int,
    safety: str,
    response_time: float
):
    evaluation = Evaluation(
        prompt=prompt,
        llm_response=llm_response,
        accuracy=accuracy,
        relevance=relevance,
        completeness=completeness,
        overall_score=overall_score,
        safety=safety,
        response_time=response_time
    )

    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)

    return evaluation