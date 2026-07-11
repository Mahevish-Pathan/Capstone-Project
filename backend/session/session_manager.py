import uuid
from datetime import datetime
from typing import Optional, Tuple


MAX_QUESTIONS = 20


class SessionManager:


    def __init__(self):

        self.sessions = {}


    # ---------------------------------
    # CREATE NEW SESSION
    # ---------------------------------

    def create_session(self):

        session_id = str(uuid.uuid4())

        self.sessions[session_id] = {

            "count": 0,

            "created_at": datetime.now(),

            "history": []

        }

        return session_id



    # ---------------------------------
    # CHECK LIMIT
    # ---------------------------------

    def check_limit(
        self,
        session_id
    ):

        if session_id not in self.sessions:

            return False


        return (
            self.sessions[session_id]["count"]
            >= MAX_QUESTIONS
        )



    # ---------------------------------
    # INCREASE QUESTION COUNT
    # ---------------------------------

    def increase_count(
        self,
        session_id
    ):

        if session_id in self.sessions:

            self.sessions[session_id]["count"] += 1



    # ---------------------------------
    # STORE CHAT HISTORY
    # ---------------------------------

    def add_message(
        self,
        session_id,
        user_message,
        bot_response,
        sources=None
    ):


        if session_id not in self.sessions:

            return



        self.sessions[session_id]["history"].append(

            {

                "timestamp":
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),


                "user":
                    user_message,


                "assistant":
                    bot_response,


                "sources":
                    sources or []

            }

        )



    # ---------------------------------
    # GET SESSION HISTORY
    # ---------------------------------

    def get_history(
        self,
        session_id
    ):


        if session_id not in self.sessions:

            return []


        return self.sessions[session_id]["history"]



    # ---------------------------------
    # PREPARE SESSION
    # ---------------------------------

    def prepare_session(
        self,
        session_id: Optional[str]
    ) -> Tuple[str,bool]:


        if session_id is None:

            return self.create_session(), False



        if session_id not in self.sessions:

            return self.create_session(), False



        if self.check_limit(session_id):


            return self.create_session(), True



        return session_id, False



    # ---------------------------------
    # SESSION INFO
    # ---------------------------------

    def get_session_info(
        self,
        session_id
    ):


        if session_id not in self.sessions:

            return {}


        count = self.sessions[session_id]["count"]


        return {


            "session_id":
                session_id,


            "question_number":
                count,


            "questions_remaining":
                MAX_QUESTIONS-count,


            "max_questions":
                MAX_QUESTIONS

        }



    # ---------------------------------
    # ALL SESSION HISTORY
    # ---------------------------------

    def get_all_sessions(self):


        data = []


        for session_id, value in self.sessions.items():


            data.append(

                {

                    "session_id":
                        session_id,


                    "created_at":
                        str(
                            value["created_at"]
                        ),


                    "questions":
                        value["count"]

                }

            )


        return data




session_manager = SessionManager()