from sqlalchemy import Column, Integer, String, Float
from app.database.database import Base

class Evaluation(Base):

    __tablename__ = "evaluation_history"

    id = Column(Integer, primary_key=True, index=True)

    prompt = Column(String)

    llm_response = Column(String)

    accuracy = Column(Integer)

    relevance = Column(Integer)

    completeness = Column(Integer)

    overall_score = Column(Integer)

    safety = Column(String)

    response_time = Column(Float)