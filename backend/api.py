from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

import shutil
import os
from pathlib import Path
from contextlib import nullcontext

import morse_ai

from backend.whisper_module import transcribe_audio
from backend.semantic_module import calculate_similarity
from backend.audio_analysis import analyze_audio as extract_audio_features
from backend.scoring import calculate_final_score
from backend.report_generator import generate_pdf
from backend.waveform import generate_waveform

from backend.database import (
    register_user,
    login_user,
    save_analysis,
    get_user_history,
    get_analysis
)

# ============================================================
# MORSE AI MONITORING
# ============================================================

MORSE_ENABLED = bool(os.getenv('MORSE_API_KEY'))

if MORSE_ENABLED:
    try:
        morse_ai.init()
        print('Morse AI monitoring initialized')
    except Exception as morse_error:
        MORSE_ENABLED = False
        print(f'Morse AI initialization skipped: {morse_error}')
else:
    print('Morse AI disabled: API key not available')


# ============================================================
# BASE DIRECTORY
# ============================================================

# Always use the folder containing this api.py file.
# This prevents problems caused by the terminal's current folder.

BASE_DIR = Path(__file__).resolve().parent


# ============================================================
# DIRECTORIES
# ============================================================

UPLOAD_DIR = BASE_DIR / "uploads"
REPORT_DIR = BASE_DIR / "reports"

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Voice-Based Concept Understanding Analyser API"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return {
        "status": "running",
        "project": (
            "Voice-Based Concept "
            "Understanding Analyser"
        ),
        "type": "Internship Project",
        "version": "2.0"
    }


# ============================================================
# REGISTER
# ============================================================

@app.post("/register")
def register(
    fullname: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):

    return register_user(
        fullname,
        email,
        password
    )


# ============================================================
# LOGIN
# ============================================================

@app.post("/login")
def login(
    email: str = Form(...),
    password: str = Form(...)
):

    return login_user(
        email,
        password
    )


# ============================================================
# ANALYZE AUDIO
# ============================================================

@app.post("/analyze")
async def analyze_audio_api(

    file: UploadFile = File(...),

    topic: str = Form(...),

    user_id: int = Form(...)

):

    try:
        with (morse_ai.run("VBCUA audio analysis") if MORSE_ENABLED else nullcontext()):

            # ====================================================
            # STEP 1: SAVE UPLOADED AUDIO
            # ====================================================

            # Protect against directory traversal
            safe_filename = os.path.basename(
                file.filename
            )

            file_path = UPLOAD_DIR / safe_filename

            with open(
                file_path,
                "wb"
            ) as buffer:

                shutil.copyfileobj(
                    file.file,
                    buffer
                )


            # Convert Path to string for existing modules
            audio_file_path = str(file_path)


            # ====================================================
            # STEP 2: SPEECH TO TEXT
            # ====================================================

            transcript = transcribe_audio(
                audio_file_path
            )


            # ====================================================
            # STEP 3: AI + SEMANTIC EVALUATION
            #
            # calculate_similarity():
            #
            # 1. Sends topic + transcript to Gemini
            # 2. Gets the correct conceptual answer
            # 3. Evaluates the student's answer
            # 4. Uses Sentence-BERT semantic similarity
            # 5. Returns the combined semantic score
            # ====================================================

            print(f"[VBCUA DEBUG] Topic received: {topic!r}")
            semantic_result = calculate_similarity(
                transcript,
                topic
            )


            # ====================================================
            # STEP 4: AUDIO ANALYSIS
            # ====================================================

            audio_features = extract_audio_features(
                audio_file_path,
                transcript
            )


            # ====================================================
            # STEP 5: GENERATE WAVEFORM
            # ====================================================

            waveform_path = generate_waveform(
                audio_file_path
            )

            # Make sure the returned path is an absolute path
            waveform_path = str(
                Path(waveform_path).resolve()
            )


            # ====================================================
            # STEP 6: EXISTING FINAL SCORING
            # ====================================================

            score_result = calculate_final_score(

                semantic_result[
                    "similarity_score"
                ],

                audio_features

            )


            # ====================================================
            # STEP 7: GET LLM RESULTS
            # ====================================================

            llm_status = semantic_result.get(
                "llm_status",
                "Not Available"
            )

            llm_score = semantic_result.get(
                "llm_score",
                0
            )

            correct_answer = semantic_result.get(
                "correct_answer",
                ""
            )

            explanation = semantic_result.get(
                "explanation",
                ""
            )

            missing_points = semantic_result.get(
                "missing_points",
                []
            )

            llm_feedback = semantic_result.get(
                "llm_feedback",
                ""
            )


            # ====================================================
            # STEP 8: FORMAT MISSING CONCEPTS
            # ====================================================

            if missing_points:

                missing_text = "\n".join(

                    f"- {point}"

                    for point in missing_points

                )

            else:

                missing_text = (
                    "No major missing concepts identified."
                )


            # ====================================================
            # STEP 9: COMBINED FEEDBACK
            # ====================================================

            combined_feedback = f"""
    AI Answer Evaluation

    Status:
    {llm_status}

    LLM Score:
    {llm_score}%

    Correct Answer:
    {correct_answer}

    Explanation:
    {explanation}

    Missing Concepts:
    {missing_text}

    AI Feedback:
    {llm_feedback}

    Speech Analysis:
    {score_result["feedback"]}
    """


            # ====================================================
            # STEP 10: GENERATE PDF REPORT
            # ====================================================

            pdf_path = generate_pdf({

                "topic": topic,

                "transcript": transcript,

                "similarity_score": (
                    semantic_result[
                        "similarity_score"
                    ]
                ),

                "fluency_score": (
                    score_result[
                        "fluency_score"
                    ]
                ),

                "final_score": (
                    score_result[
                        "final_score"
                    ]
                ),

                "understanding_level": (
                    semantic_result[
                        "understanding_level"
                    ]
                ),

                "llm_status": llm_status,

                "llm_score": llm_score,

                "correct_answer": correct_answer,

                "explanation": explanation,

                "missing_points": missing_points,

                "llm_feedback": llm_feedback,

                "feedback": combined_feedback

            })


            # ----------------------------------------------------
            # Convert generated PDF path to absolute path
            # ----------------------------------------------------

            if pdf_path:

                pdf_path = Path(
                    str(pdf_path)
                )

                # If report_generator returned a relative path,
                # first check whether it already exists relative
                # to the current working directory.

                if not pdf_path.is_absolute():

                    current_path = Path.cwd() / pdf_path

                    backend_path = BASE_DIR / pdf_path

                    if current_path.exists():

                        pdf_path = current_path

                    elif backend_path.exists():

                        pdf_path = backend_path

                    else:

                        # Default location
                        pdf_path = backend_path

                pdf_path = pdf_path.resolve()

            else:

                pdf_path = None


            # ====================================================
            # STEP 11: VERIFY GENERATED FILES
            # ====================================================

            waveform_exists = (
                waveform_path
                and Path(waveform_path).exists()
            )

            pdf_exists = (
                pdf_path
                and pdf_path.exists()
            )


            # ====================================================
            # STEP 12: SAVE TO DATABASE
            # ====================================================

            save_result = save_analysis(

                user_id=user_id,

                topic=topic,

                transcription=transcript,

                semantic_score=(
                    semantic_result[
                        "similarity_score"
                    ]
                ),

                fluency_score=(
                    score_result[
                        "fluency_score"
                    ]
                ),

                overall_score=(
                    score_result[
                        "final_score"
                    ]
                ),

                feedback=combined_feedback,

                pdf_path=(
                    str(pdf_path)
                    if pdf_path
                    else ""
                )

            )


            # ====================================================
            # STEP 13: RETURN RESULT
            # ====================================================

            return {

                "status": "success",

                "filename": file.filename,

                "user_id": user_id,

                "topic": topic,


                # ----------------------------------------------
                # SPEECH TO TEXT
                # ----------------------------------------------

                "transcript": transcript,


                # ----------------------------------------------
                # SEMANTIC / AI EVALUATION
                # ----------------------------------------------

                "reference": semantic_result.get(
                    "reference",
                    correct_answer
                ),

                "similarity_score": (
                    semantic_result[
                        "similarity_score"
                    ]
                ),

                "understanding_level": (
                    semantic_result[
                        "understanding_level"
                    ]
                ),


                # ----------------------------------------------
                # LLM INFORMATION
                # ----------------------------------------------

                "llm_status": llm_status,

                "llm_score": llm_score,

                "correct_answer": correct_answer,

                "explanation": explanation,

                "missing_points": missing_points,

                "llm_feedback": llm_feedback,


                # ----------------------------------------------
                # AUDIO ANALYSIS
                # ----------------------------------------------

                "audio_features": audio_features,

                "fluency_score": (
                    score_result[
                        "fluency_score"
                    ]
                ),


                # ----------------------------------------------
                # FINAL SCORE
                # ----------------------------------------------

                "final_score": (
                    score_result[
                        "final_score"
                    ]
                ),


                # ----------------------------------------------
                # COMBINED FEEDBACK
                # ----------------------------------------------

                "feedback": combined_feedback,


                # ----------------------------------------------
                # WAVEFORM
                # ----------------------------------------------

                "waveform": (
                    str(waveform_path)
                    if waveform_path
                    else None
                ),

                "waveform_exists": waveform_exists,


                # ----------------------------------------------
                # PDF REPORT
                # ----------------------------------------------

                "pdf_path": (
                    str(pdf_path)
                    if pdf_path
                    else None
                ),

                "pdf_exists": pdf_exists,


                # ----------------------------------------------
                # DATABASE
                # ----------------------------------------------

                "database_save": save_result

            }


        # ========================================================
        # ERROR HANDLING
        # ========================================================

    except Exception as e:

        return {

            "status": "error",

            "message": str(e)

        }


# ============================================================
# SAVE ANALYSIS
# ============================================================

    finally:
        if MORSE_ENABLED:
            try:
                morse_ai.flush()
            except Exception as morse_error:
                print(f'Morse AI flush warning: {morse_error}')


@app.post("/save-analysis")
def save_analysis_api(

    user_id: int = Form(...),

    topic: str = Form(...),

    transcription: str = Form(...),

    semantic_score: float = Form(...),

    fluency_score: float = Form(...),

    overall_score: float = Form(...),

    feedback: str = Form(...),

    pdf_path: str = Form(...)

):

    return save_analysis(

        user_id=user_id,

        topic=topic,

        transcription=transcription,

        semantic_score=semantic_score,

        fluency_score=fluency_score,

        overall_score=overall_score,

        feedback=feedback,

        pdf_path=pdf_path

    )


# ============================================================
# HISTORY
# ============================================================

@app.get("/history/{user_id}")
def history(user_id: int):

    records = get_user_history(
        user_id
    )

    return {

        "status": "success",

        "history": [
            dict(row)
            for row in records
        ]

    }


# ============================================================
# REPORT
# ============================================================

@app.get("/report/{report_id}")
def report(report_id: int):

    record = get_analysis(
        report_id
    )

    if record is None:

        return {

            "status": "error",

            "message": "Report not found"

        }


    return {

        "status": "success",

        "report": dict(record)

    }
