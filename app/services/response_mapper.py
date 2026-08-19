from app.schemas.chat import ChatResponse


class ResponseMapper:

    @staticmethod
    def to_chat_response(state):

        workflow_status = state.get(
            "workflow_status"
        )

        # -------------------------
        # Waiting for user
        # -------------------------

        if workflow_status == "WAITING_FOR_USER":

            return ChatResponse(
                status="WAITING_FOR_USER",

                assistant_message=state.get(
                    "assistant_message",
                    "I need some additional information."
                ),

                analysis=None
            )

        # -------------------------
        # Investigation completed
        # -------------------------

        if workflow_status == "COMPLETED":

            return ChatResponse(
                status="COMPLETED",

                assistant_message=state.get(
                    "assistant_message",
                    "Investigation completed."
                ),

                analysis={
                    "investigation_plan":
                        state.get(
                            "investigation_plan",
                            []
                        ),

                    "hypotheses":
                        state.get(
                            "hypotheses",
                            []
                        ),

                    "evidence":
                        state.get(
                            "evidence",
                            []
                        ),

                    "validated_hypotheses":
                        state.get(
                            "validated_hypotheses",
                            []
                        ),

                    "root_cause":
                        state.get(
                            "root_cause",
                            {}
                        ),

                    "recommendations":
                        state.get(
                            "recommendations",
                            []
                        ),

                    "report":
                        state.get(
                            "report",
                            ""
                        )
                }
            )

        # -------------------------
        # Fallback
        # -------------------------

        return ChatResponse(
            status=workflow_status or "RUNNING",

            assistant_message=state.get(
                "assistant_message",
                "I'm processing your investigation."
            ),

            analysis=None
        )