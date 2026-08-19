from sqlalchemy.orm import Session

from app.database.chat_repository import ChatRepository
from app.database.session_repository import SessionRepository
from app.database.investigation_repository import InvestigationRepository

from app.graph.workflow import graph


class ConversationService:

    @staticmethod
    def chat(
        db: Session,
        session_id: str,
        message: str,
    ):

        # --------------------------------------------------
        # 1. Get or create the chat session
        # --------------------------------------------------

        session = SessionRepository.get_session(
            db,
            session_id,
        )

        if session is None:
            session = SessionRepository.create_session(
                db,
                session_id,
            )

        # --------------------------------------------------
        # 2. Save user's message
        # --------------------------------------------------

        ChatRepository.save_message(
            db=db,
            session_id=session_id,
            role="user",
            message=message,
        )

        # --------------------------------------------------
        # 3. Load conversation history
        # --------------------------------------------------

        history = ChatRepository.get_chat_history(
            db,
            session_id,
        )

        conversation = [
            {
                "role": msg.role,
                "message": msg.message,
            }
            for msg in history
        ]

        # --------------------------------------------------
        # 4. Load investigation memory
        # --------------------------------------------------

        memory = InvestigationRepository.get_memory(
            db,
            session_id,
        )

        if memory is None:
            memory = InvestigationRepository.create_memory(
                db,
                session_id,
            )

        # --------------------------------------------------
        # 5. Build LangGraph state
        # --------------------------------------------------

        state = {

            # Conversation
            "session_id": session_id,
            "conversation": conversation,
            "latest_message": message,

            # Readiness
            "readiness_status": (
                memory.status
                if memory.status
                else "COLLECTING_INFORMATION"
            ),
            "follow_up_questions": [],
            "assistant_message": "",

            # Workflow
            "workflow_status": "IDLE",

            # Investigation memory
            "investigation_memory": {
                "resource_type": memory.resource_type,
                "resource_name": memory.resource_name,
                "resource_group": memory.resource_group,
                "subscription_id": memory.subscription_id,
                "problem": memory.problem,
                "time_window": memory.time_window,
                "last_question": memory.last_question,
            },

            # Incident
            "incident": message,
            "resource": memory.resource_type or "",
            "resource_name": memory.resource_name or "",
            "resource_group": memory.resource_group or "",
            "subscription": memory.subscription_id or "",
            "region": "",
            "problem": memory.problem or "",
            "incident_category": "",

            # Investigation
            "hypotheses": [],
            "evidence_requirements": [],
            "collected_evidence": [],
            "validated_hypotheses": [],

            # Final RCA
            "root_cause": {},
            "recommendations": [],
            "report": "",
        }

        # --------------------------------------------------
        # 6. Execute complete LangGraph workflow
        # --------------------------------------------------

        result = graph.invoke(state)

        # --------------------------------------------------
        # 7. Determine workflow result
        # --------------------------------------------------

        workflow_status = result.get(
            "workflow_status",
            "WAITING_FOR_USER",
        )

        follow_up_questions = result.get(
            "follow_up_questions",
            [],
        )

        # --------------------------------------------------
        # 8. Determine assistant message
        # --------------------------------------------------

        if workflow_status == "COMPLETED":

            assistant_message = (
                "Root cause analysis completed."
            )

        else:

            assistant_message = result.get(
                "assistant_message",
                "",
            )

            if not assistant_message and follow_up_questions:
                assistant_message = follow_up_questions[-1]

        # --------------------------------------------------
        # 9. Update persistent investigation memory
        # --------------------------------------------------

        memory.status = result.get(
            "readiness_status",
            memory.status,
        )

        memory.resource_type = (
            result.get(
                "resource",
                memory.resource_type,
            )
            or memory.resource_type
        )

        memory.resource_name = (
            result.get(
                "resource_name",
                memory.resource_name,
            )
            or memory.resource_name
        )

        memory.resource_group = (
            result.get(
                "resource_group",
                memory.resource_group,
            )
            or memory.resource_group
        )

        memory.subscription_id = (
            result.get(
                "subscription",
                memory.subscription_id,
            )
            or memory.subscription_id
        )

        memory.problem = (
            result.get(
                "problem",
                memory.problem,
            )
            or memory.problem
        )

        # --------------------------------------------------
        # 10. Update last follow-up question
        # --------------------------------------------------

        if follow_up_questions:

            memory.last_question = (
                follow_up_questions[-1]
            )

        else:

            memory.last_question = None

        InvestigationRepository.update_memory(
            db,
            memory,
        )

        # --------------------------------------------------
        # 11. Save assistant response
        # --------------------------------------------------

        if assistant_message:

            ChatRepository.save_message(
                db=db,
                session_id=session_id,
                role="assistant",
                message=assistant_message,
            )

        # --------------------------------------------------
        # 12. Build final API response
        # --------------------------------------------------

        if workflow_status == "COMPLETED":

            analysis = {
                "root_cause": result.get(
                    "root_cause",
                    {},
                ),
                "recommendations": result.get(
                    "recommendations",
                    [],
                ),
                "report": result.get(
                    "report",
                    "",
                ),
            }

        else:

            analysis = None

        return {
            "session_id": session_id,
            "status": workflow_status,
            "assistant_message": assistant_message,
            "analysis": analysis,
        }