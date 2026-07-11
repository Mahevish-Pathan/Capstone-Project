from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel
import numpy as np

from app.backend.mcp_router import handle_mcp_query
from app.backend.session.session_manager import session_manager

from app.backend.rag.embeddings import EmbeddingModel
from app.backend.rag.vectordb import VectorDatabase
from app.backend.rag.retriever import Retriever

from app.backend.services.chat_service import ChatService

from app.utils.logger import Logger


router = APIRouter()


# ==================================================
# Convert numpy values into JSON serializable values
# ==================================================

def clean_json(data):

    if isinstance(data, dict):

        return {
            key: clean_json(value)
            for key, value in data.items()
        }

    elif isinstance(data, list):

        return [
            clean_json(item)
            for item in data
        ]

    elif isinstance(data, np.float32):

        return float(data)

    elif isinstance(data, np.float64):

        return float(data)

    elif isinstance(data, np.int64):

        return int(data)

    else:

        return data



# ==================================================
# Request Model
# ==================================================

class ChatRequest(BaseModel):

    query: str
    session_id: Optional[str] = None



def _attach_session_info(
        response: dict,
        session_id: str,
        session_reset: bool
):

    session_info = session_manager.get_session_info(session_id)

    response["session_id"] = session_id
    response["session_reset"] = session_reset
    response["question_number"] = session_info["question_number"]
    response["questions_remaining"] = session_info["questions_remaining"]
    response["max_questions"] = session_info["max_questions"]

    return response



# ==================================================
# Chat API
# ==================================================

@router.post("/chat")
def chat(request: ChatRequest):


    session_id, session_reset = session_manager.prepare_session(
        request.session_id
    )


    # ---------------------------------------------
    # STEP 1 : MCP DATABASE CHECK
    # ---------------------------------------------

    mcp_result = handle_mcp_query(
        request.query
    )


    if mcp_result:


        session_manager.increase_count(
            session_id
        )


        response = _attach_session_info(

            {

                "question": request.query,

                "answer": str(mcp_result),

                "source_type": "PostgreSQL Database",

                "sources":
                [
                    {
                        "source": "PostgreSQL Database",
                        "table": "Hospital Database",
                        "page": "-"
                    }
                ],

                "evaluation": {}

            },

            session_id,

            session_reset

        )


        Logger.write(
            "logs/completed",
            str(response)
        )


        return clean_json(response)



    # ---------------------------------------------
    # STEP 2 : LOAD VECTOR DATABASE
    # ---------------------------------------------

    embedding_model = EmbeddingModel()

    vector_db = VectorDatabase()

    vector_db.load_index()


    retriever = Retriever(

        vector_db=vector_db,

        embedding_model=embedding_model

    )



    # ---------------------------------------------
    # STEP 3 : RETRIEVE DOCUMENTS
    # ---------------------------------------------

    results = retriever.retrieve(

        request.query

    )


    context_chunks = []

    sources = []

    source_type = "Document"



    for doc, score in results:


        metadata = (

            doc.metadata

            if doc.metadata

            else {}

        )


        filename = metadata.get(

            "file_name",

            metadata.get(
                "source",
                "Unknown"
            )

        )


        page = metadata.get(

            "page",

            "N/A"

        )


        doc_type = metadata.get(

            "type",

            "PDF Document"

        )


        source_type = doc_type



        context_chunks.append(

            f"""
Source:
{filename}

Page:
{page}

Content:
{doc.page_content}
"""

        )



        sources.append(

            {

                "source": filename,

                "type": doc_type,

                "page": page,

                "score": float(score)

            }

        )



    context = "\n\n".join(

        context_chunks

    )



    Logger.write(

        "logs/rag",

        context

    )



    # ---------------------------------------------
    # STEP 4 : GENERATE ANSWER
    # ---------------------------------------------

    chat_service = ChatService()


    try:

        answer = chat_service.generate_answer(

            request.query,

            context

        )


    except Exception as e:


        Logger.write(

            "logs/error",

            str(e)

        )


        answer = (

            "I am temporarily unable to generate "

            "a response. Please try again later."

        )



    Logger.write(

        "logs/reason",

        answer

    )



    # ---------------------------------------------
    # STEP 5 : EVALUATION DISABLED
    # Evaluation runs separately using:
    # python app/evaluation/run_evaluation.py
    # ---------------------------------------------

    evaluation_report = {}



    Logger.write(

        "logs/evaluation",

        "Evaluation skipped during chatbot runtime"

    )



    # ---------------------------------------------
    # FINAL RESPONSE
    # ---------------------------------------------

    session_manager.increase_count(

        session_id

    )


    response = _attach_session_info(

        {

            "question": request.query,

            "answer": answer,

            "source_type": source_type,

            "sources": sources,

            "evaluation": evaluation_report

        },

        session_id,

        session_reset

    )



    Logger.write(

        "logs/completed",

        str(response)

    )



    return clean_json(response)




# ==================================================
# Create New Session
# ==================================================

@router.post("/session/new")
def create_new_session():


    session_id = session_manager.create_session()


    return {

        "session_id": session_id,

        "max_questions":

            session_manager.get_session_info(session_id)["max_questions"]

    }