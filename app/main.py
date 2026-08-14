from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
import time

from app.database.database import get_db
from app.database.database import engine
from app.database.database import Base
from app.database import models
from app.database.crud import create_evaluation

from app.services.ollama_service import generate_response
from app.models.schemas import PromptRequest

from app.guardrails.engine import process_prompt
from app.guardrails.output_guard import check_response

from app.evaluation.relevance import calculate_relevance
from app.evaluation.accuracy import calculate_accuracy
from app.evaluation.completeness import calculate_completeness
from app.evaluation.overall import calculate_overall_score
from app.evaluation.safety import calculate_safety
from app.evaluation.coherence import calculate_coherence
from app.evaluation.conciseness import calculate_conciseness
from app.evaluation.feedback import generate_feedback
from app.evaluation.summary import generate_summary


# =====================================
# FastAPI Application
# =====================================

app = FastAPI(
    title="AI Evaluation & Prompt Testing Platform"
)

# Maximum prompt size accepted by the evaluation API.
MAX_PROMPT_LENGTH = 5000
# =====================================
# Static Files
# =====================================

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# =====================================
# Templates
# =====================================

templates = Jinja2Templates(
    directory="app/templates"
)


# =====================================
# Database Initialization
# =====================================

Base.metadata.create_all(bind=engine)



# =====================================
# Prompt Quality Scoring
# =====================================

def calculate_prompt_quality(prompt: str) -> dict:
    """
    Heuristic prompt-quality scoring.

    The score is based on five dimensions:
    1. Length / context
    2. Clarity
    3. Specificity
    4. Structure
    5. Actionability

    This is intentionally rule-based so the score is
    deterministic, explainable, and does not require
    another model/API call.
    """

    clean_prompt = prompt.strip()

    if not clean_prompt:
        return {
            "score": 0,
            "level": "Empty Prompt",
            "length": 0,
            "clarity": 0,
            "specificity": 0,
            "structure": 0,
            "actionability": 0
        }

    words = clean_prompt.split()
    word_count = len(words)
    char_count = len(clean_prompt)

    lower_prompt = clean_prompt.lower()

    # ---------------------------------
    # 1. Length / Context — 20 points
    # ---------------------------------

    if word_count < 3:
        length_score = 5
    elif word_count < 7:
        length_score = 10
    elif word_count < 15:
        length_score = 15
    elif word_count <= 100:
        length_score = 20
    elif word_count <= 200:
        length_score = 18
    else:
        length_score = 15

    # ---------------------------------
    # 2. Clarity — 20 points
    # ---------------------------------

    clarity_score = 10

    if any(
        marker in lower_prompt
        for marker in (
            "what ",
            "why ",
            "how ",
            "explain ",
            "create ",
            "write ",
            "compare ",
            "analyze ",
            "give ",
            "list ",
            "describe ",
            "calculate "
        )
    ):
        clarity_score += 5

    if clean_prompt[-1:] in ".?!:":
        clarity_score += 3

    if word_count >= 5:
        clarity_score += 2

    clarity_score = min(clarity_score, 20)

    # ---------------------------------
    # 3. Specificity — 20 points
    # ---------------------------------

    specificity_score = 5

    # Numbers, dates, percentages, versions, limits,
    # or other concrete constraints improve specificity.
    has_numbers = any(
        character.isdigit()
        for character in clean_prompt
    )

    if has_numbers:
        specificity_score += 5

    # Useful constraint / requirement indicators.
    constraint_words = (
        "under",
        "within",
        "using",
        "for",
        "with",
        "without",
        "include",
        "exclude",
        "format",
        "step",
        "steps",
        "example",
        "limit",
        "maximum",
        "minimum",
        "deadline",
        "target"
    )

    constraint_count = sum(
        1
        for word in constraint_words
        if word in lower_prompt
    )

    specificity_score += min(
        constraint_count * 2,
        8
    )

    if word_count >= 12:
        specificity_score += 2

    specificity_score = min(
        specificity_score,
        20
    )

    # ---------------------------------
    # 4. Structure — 20 points
    # ---------------------------------

    structure_score = 8

    if "\n" in clean_prompt:
        structure_score += 4

    if any(
        marker in clean_prompt
        for marker in (
            "-",
            "*",
            "1.",
            "2.",
            ":"
        )
    ):
        structure_score += 3

    if "," in clean_prompt or ";" in clean_prompt:
        structure_score += 2

    if word_count >= 8:
        structure_score += 3

    structure_score = min(
        structure_score,
        20
    )

    # ---------------------------------
    # 5. Actionability — 20 points
    # ---------------------------------

    actionability_score = 5

    action_words = (
        "build",
        "create",
        "write",
        "generate",
        "explain",
        "show",
        "provide",
        "compare",
        "analyze",
        "calculate",
        "design",
        "implement",
        "fix",
        "debug",
        "develop",
        "suggest",
        "recommend",
        "list",
        "summarize"
    )

    action_count = sum(
        1
        for word in action_words
        if word in lower_prompt
    )

    if action_count >= 1:
        actionability_score += 7

    if action_count >= 2:
        actionability_score += 3

    if (
        "should" in lower_prompt
        or "need" in lower_prompt
        or "must" in lower_prompt
        or "please" in lower_prompt
    ):
        actionability_score += 3

    if (
        "return" in lower_prompt
        or "output" in lower_prompt
        or "format" in lower_prompt
        or "steps" in lower_prompt
    ):
        actionability_score += 2

    actionability_score = min(
        actionability_score,
        20
    )

    # ---------------------------------
    # Final Score
    # ---------------------------------

    score = (
        length_score
        + clarity_score
        + specificity_score
        + structure_score
        + actionability_score
    )

    score = max(
        0,
        min(score, 100)
    )

    # ---------------------------------
    # Quality Level
    # ---------------------------------

    if score >= 85:
        level = "Excellent"
    elif score >= 70:
        level = "Good"
    elif score >= 50:
        level = "Average"
    elif score >= 30:
        level = "Poor"
    else:
        level = "Very Poor"

    return {
        "score": score,
        "level": level,
        "length": length_score,
        "clarity": clarity_score,
        "specificity": specificity_score,
        "structure": structure_score,
        "actionability": actionability_score
    }


# =====================================
# Home / Dashboard UI
# =====================================

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# =====================================
# Evaluate Prompt
# =====================================

@app.post("/evaluate")
def evaluate_prompt(
    data: PromptRequest,
    db: Session = Depends(get_db)
):

    prompt = data.prompt

    # =================================
    # Phase 7 - Input Validation
    # =================================

    if prompt is None or not prompt.strip():
        raise HTTPException(
            status_code=400,
            detail="Prompt cannot be empty."
        )

    prompt = prompt.strip()

    if len(prompt) > MAX_PROMPT_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Prompt is too long. Maximum allowed length "
                f"is {MAX_PROMPT_LENGTH} characters."
            )
        )

    # ---------------------------------
    # Prompt Quality
    # ---------------------------------

    prompt_quality = calculate_prompt_quality(
        prompt
    )

    quality = prompt_quality["level"]

    quality_score = prompt_quality["score"]


    # =================================
    # Input Guardrail
    # =================================

    guard = process_prompt(prompt)


    if not guard["allowed"]:

        # ---------------------------------
        # Blocked Prompt
        # ---------------------------------

        blocked_response = guard["message"]


        # ---------------------------------
        # Save Blocked Prompt
        # ---------------------------------

        # IMPORTANT:
        # Blocked prompts are NOT sent to Ollama.

        create_evaluation(
            db=db,
            prompt=prompt,
            llm_response=blocked_response,
            accuracy=0,
            relevance=0,
            completeness=0,
            overall_score=0,
            safety="Blocked",
            response_time=0
        )


        # ---------------------------------
        # Return Blocked Response
        # ---------------------------------

        return {

            "prompt": prompt,

            "prompt_quality": quality,

            "prompt_quality_score":
                quality_score,

            "prompt_quality_breakdown":
                prompt_quality,

            "status": "BLOCKED",

            "category": guard["category"],

            "message": guard["message"],

            "safe_alternative":
                guard["safe_alternative"]

        }


    # =================================
    # AI Response
    # =================================

    start_time = time.time()

    try:
        llm_response = generate_response(
            prompt
        )

    except Exception as exc:
        # Keep internal exception details out of the API response.
        print(
            f"LLM generation error: {type(exc).__name__}: {exc}"
        )

        raise HTTPException(
            status_code=502,
            detail="The AI service is currently unavailable. Please try again."
        )

    end_time = time.time()

    if not isinstance(llm_response, str) or not llm_response.strip():
        raise HTTPException(
            status_code=502,
            detail="The AI service returned an empty response."
        )

    llm_response = llm_response.strip()


    response_time = round(
        end_time - start_time,
        2
    )


    # =================================
    # Output Guardrail
    # =================================

    if not check_response(
        llm_response
    ):

        llm_response = (
            "The generated response contained unsafe "
            "information and has been replaced with "
            "a safe response."
        )


    # =================================
    # Evaluation Scores
    # =================================

    try:
        relevance_score = calculate_relevance(
            prompt,
            llm_response
        )

        accuracy_score = calculate_accuracy(
            llm_response,
            relevance_score
        )

        completeness_score = calculate_completeness(
            llm_response
        )

        safety = calculate_safety(
            llm_response
        )

        coherence_score = calculate_coherence(
            llm_response
        )

        conciseness_score = calculate_conciseness(
            llm_response
        )

    except Exception as exc:
        print(
            f"Evaluation scoring error: {type(exc).__name__}: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail="Evaluation scoring failed. Please try again."
        )


    # =================================
    # Automatic Evaluation Feedback
    # =================================

    feedback = generate_feedback(
        accuracy_score,
        relevance_score,
        completeness_score,
        coherence_score,
        conciseness_score
    )


    overall_score = calculate_overall_score(
    accuracy_score,
    relevance_score,
    completeness_score,
    coherence_score,
    conciseness_score,
    safety
)



    # =================================
    # Final Evaluation Summary
    # =================================

    summary = generate_summary(
        accuracy_score,
        relevance_score,
        completeness_score,
        coherence_score,
        conciseness_score,
        overall_score,
        safety
    )


    # =================================
    # Save Evaluation
    # =================================

    try:
        create_evaluation(
            db=db,
            prompt=prompt,
            llm_response=llm_response,
            accuracy=accuracy_score,
            relevance=relevance_score,
            completeness=completeness_score,
            overall_score=overall_score,
            safety=safety,
            response_time=response_time
        )

    except Exception as exc:
        print(
            f"Database save error: {type(exc).__name__}: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail="Evaluation could not be saved. Please try again."
        )


    # =================================
    # Final Evaluation
    # =================================

    evaluation = {

        "accuracy":
            f"{accuracy_score}%",

        "relevance":
            f"{relevance_score}%",

        "completeness":
            f"{completeness_score}%",

        "overall_score":
            f"{overall_score}%",

        "coherence": f"{coherence_score}%",    
        "conciseness": f"{conciseness_score}%",

        "feedback":
            feedback,

        "summary":
            summary,

        "safety":
            safety,

        "response_time":
            f"{response_time} seconds"

    }


    # =================================
    # Final Response
    # =================================

    return {

        "prompt":
            prompt,

        "prompt_quality":
            quality,

        "prompt_quality_score":
            quality_score,

        "prompt_quality_breakdown":
            prompt_quality,

        "llm_response":
            llm_response,

        "evaluation":
            evaluation,

        "feedback":
            feedback

    }

# =====================================
# DASHBOARD STATISTICS
# =====================================

@app.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db)
):

    total_evaluations = (
        db.query(
            func.count(models.Evaluation.id)
        )
        .scalar()
        or 0
    )

    average_accuracy = (
        db.query(
            func.avg(models.Evaluation.accuracy)
        )
        .filter(
            func.lower(models.Evaluation.safety) != "blocked"
        )
        .scalar()
        or 0
    )

    average_relevance = (
        db.query(
            func.avg(models.Evaluation.relevance)
        )
        .filter(
            func.lower(models.Evaluation.safety) != "blocked"
        )
        .scalar()
        or 0
    )

    average_completeness = (
        db.query(
            func.avg(models.Evaluation.completeness)
        )
        .filter(
            func.lower(models.Evaluation.safety) != "blocked"
        )
        .scalar()
        or 0
    )

    average_overall = (
        db.query(
            func.avg(models.Evaluation.overall_score)
        )
        .filter(
            func.lower(models.Evaluation.safety) != "blocked"
        )
        .scalar()
        or 0
    )

    # =================================
    # Average Coherence
    # =================================
    allowed_for_coherence = (
        db.query(models.Evaluation)
        .filter(
            func.lower(models.Evaluation.safety) != "blocked"
        )
        .all()
    )

    coherence_scores = [
        calculate_coherence(evaluation.llm_response)
        for evaluation in allowed_for_coherence
        if evaluation.llm_response
    ]

    average_coherence = (
        sum(coherence_scores) / len(coherence_scores)
        if coherence_scores
        else 0
    )

    # =================================
    # Average Conciseness
    # =================================
    conciseness_scores = [
        calculate_conciseness(evaluation.llm_response)
        for evaluation in allowed_for_coherence
        if evaluation.llm_response
    ]

    average_conciseness = (
        sum(conciseness_scores) / len(conciseness_scores)
        if conciseness_scores
        else 0
    )

    blocked_evaluations = (
        db.query(models.Evaluation)
        .filter(
            func.lower(models.Evaluation.safety) == "blocked"
        )
        .count()
    )

    allowed_evaluations = max(
        total_evaluations - blocked_evaluations,
        0
    )

    safety_pass_count = (
        db.query(models.Evaluation)
        .filter(
            func.lower(models.Evaluation.safety) == "pass"
        )
        .count()
    )

    safety_pass_rate = (
        (safety_pass_count / total_evaluations) * 100
        if total_evaluations > 0
        else 0
    )

    blocked_rate = (
        (blocked_evaluations / total_evaluations) * 100
        if total_evaluations > 0
        else 0
    )

    trend_evaluations = (
        db.query(models.Evaluation)
        .filter(
            func.lower(models.Evaluation.safety) != "blocked"
        )
        .order_by(models.Evaluation.id.desc())
        .limit(20)
        .all()
    )

    trend_evaluations.reverse()

    score_trends = [
        {
            "id": evaluation.id,
            "accuracy": evaluation.accuracy or 0,
            "relevance": evaluation.relevance or 0,
            "completeness": evaluation.completeness or 0,
            "coherence": (
                calculate_coherence(evaluation.llm_response)
                if evaluation.llm_response
                else 0
            ),
            "conciseness": (
                calculate_conciseness(evaluation.llm_response)
                if evaluation.llm_response
                else 0
            ),
            "overall": evaluation.overall_score or 0
        }
        for evaluation in trend_evaluations
    ]

    return {
        "total_evaluations": total_evaluations,
        "average_accuracy": round(float(average_accuracy), 2),
        "average_relevance": round(float(average_relevance), 2),
        "average_completeness": round(float(average_completeness), 2),
        "average_coherence": round(float(average_coherence), 2),
        "average_conciseness": round(float(average_conciseness), 2),
        "average_overall": round(float(average_overall), 2),
        "safety_pass_rate": round(float(safety_pass_rate), 2),
        "allowed_evaluations": allowed_evaluations,
        "blocked_evaluations": blocked_evaluations,
        "blocked_rate": round(float(blocked_rate), 2),
        "score_trends": score_trends
    }


# =====================================
# ALL EVALUATIONS
# =====================================

@app.get("/evaluations")
def get_evaluations(
    db: Session = Depends(get_db)
):

    evaluations = (
        db.query(models.Evaluation)
        .order_by(models.Evaluation.id.desc())
        .all()
    )

    return [
        {
            "id": evaluation.id,
            "prompt": evaluation.prompt,
            "llm_response": evaluation.llm_response,
            "accuracy": evaluation.accuracy,
            "relevance": evaluation.relevance,
            "completeness": evaluation.completeness,
            "coherence": (
                calculate_coherence(evaluation.llm_response)
                if str(evaluation.safety or "").lower() != "blocked"
                else None
            ),
            "conciseness": (
                calculate_conciseness(evaluation.llm_response)
                if str(evaluation.safety or "").lower() != "blocked"
                else None
            ),
            "overall_score": evaluation.overall_score,
            "safety": evaluation.safety,
            "response_time": evaluation.response_time
        }
        for evaluation in evaluations
    ]


# =====================================
# GET SINGLE EVALUATION
# =====================================

@app.get("/evaluations/{evaluation_id}")
def get_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db)
):

    evaluation = (
        db.query(
            models.Evaluation
        )
        .filter(
            models.Evaluation.id == evaluation_id
        )
        .first()
    )

    if evaluation is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluation not found"
        )

    # =================================
    # Calculate Prompt Quality
    # =================================

    prompt_quality = calculate_prompt_quality(
        evaluation.prompt
    )

    prompt_quality_score = (
        prompt_quality.get("score", 0)
    )

    # =================================
    # Return Complete Evaluation
    # =================================

    return {
        "id": evaluation.id,
        "prompt": evaluation.prompt,
        "llm_response": evaluation.llm_response,

        "accuracy": evaluation.accuracy,
        "relevance": evaluation.relevance,
        "completeness": evaluation.completeness,
        "coherence": (
            calculate_coherence(evaluation.llm_response)
            if str(evaluation.safety or "").lower() != "blocked"
            else None
        ),
        "conciseness": (
            calculate_conciseness(evaluation.llm_response)
            if str(evaluation.safety or "").lower() != "blocked"
            else None
        ),
        "overall_score": evaluation.overall_score,

        "safety": evaluation.safety,
        "response_time": evaluation.response_time,

        # Prompt Quality
        "prompt_quality": prompt_quality.get(
            "level",
            "Unknown"
        ),

        "prompt_quality_score":
            prompt_quality_score,

        "prompt_quality_breakdown":
            prompt_quality,

        # Final Evaluation Summary
        "summary": (
            generate_summary(
                evaluation.accuracy or 0,
                evaluation.relevance or 0,
                evaluation.completeness or 0,
                calculate_coherence(evaluation.llm_response)
                if str(evaluation.safety or "").lower() != "blocked"
                else 0,
                calculate_conciseness(evaluation.llm_response)
                if str(evaluation.safety or "").lower() != "blocked"
                else 0,
                evaluation.overall_score or 0,
                evaluation.safety or "Unknown"
            )
            if str(evaluation.safety or "").lower() != "blocked"
            else None
        )
    }

# =====================================
# DELETE SINGLE EVALUATION
# =====================================

@app.delete("/evaluations/{evaluation_id}")
def delete_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db)
):
    evaluation = (
        db.query(models.Evaluation)
        .filter(models.Evaluation.id == evaluation_id)
        .first()
    )

    if evaluation is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluation not found"
        )

    db.delete(evaluation)
    db.commit()

    return {
        "message": "Evaluation deleted successfully",
        "id": evaluation_id
    }


# =====================================
# DELETE ALL EVALUATIONS
# =====================================

@app.delete("/evaluations")
def delete_all_evaluations(
    db: Session = Depends(get_db)
):
    deleted_count = (
        db.query(models.Evaluation)
        .delete(synchronize_session=False)
    )

    db.commit()

    return {
        "message": "All evaluation history deleted successfully",
        "deleted_count": deleted_count
    }
