from sqlalchemy.orm import Session
from collections.abc import Generator
import json

from app.database.chat_repository import ChatRepository
from app.database.session_repository import SessionRepository
from app.database.investigation_repository import InvestigationRepository

from app.graph.workflow import graph


NODE_MESSAGES = {
    "parser": "Analyzing incident details...",
    "hypothesis": "Generating root-cause hypotheses...",
    "evidence": "Identifying required evidence...",
    "collector": "Collecting investigation evidence...",
    "validator": "Validating hypotheses...",
    "root_cause": "Determining the most probable root cause...",
    "recommendation": "Generating recommendations...",
    "report": "Preparing RCA report...",
}


class ConversationService:

    # ==========================================================
    # BUILD STATE
    # ==========================================================

    @staticmethod
    def build_state(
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

        return state, memory


    # ==========================================================
    # UPDATE INVESTIGATION MEMORY
    # ==========================================================

    @staticmethod
    def update_memory(
        db: Session,
        memory,
        result: dict,
    ):

        # --------------------------------------------------
        # Update readiness status
        # --------------------------------------------------

        memory.status = result.get(
            "readiness_status",
            memory.status,
        )

        # --------------------------------------------------
        # Update resource information
        # --------------------------------------------------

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
        # Update last follow-up question
        # --------------------------------------------------

        follow_up_questions = result.get(
            "follow_up_questions",
            [],
        )

        if follow_up_questions:

            memory.last_question = (
                follow_up_questions[-1]
            )

        else:

            memory.last_question = None

        # --------------------------------------------------
        # Persist memory
        # --------------------------------------------------

        InvestigationRepository.update_memory(
            db,
            memory,
        )
    @staticmethod
    def update_session(
        db: Session,
        session_id: str,
        message: str,
        workflow_status: str,
    ):
        session = SessionRepository.get_session(
            db,
            session_id,
        )

        if session is None:
            return

        # Give the investigation a useful title
        if session.title == "New Investigation":
            title = message.strip().replace("\n", " ")

            if len(title) > 50:
                title = title[:50] + "..."

            SessionRepository.update_title(
                db=db,
                session=session,
                title=title,
            )

        SessionRepository.update_status(
            db=db,
            session=session,
            status=workflow_status,
        )


    # ==========================================================
    # NORMAL CHAT
    # ==========================================================

    @staticmethod
    def chat(
        db: Session,
        session_id: str,
        message: str,
    ):

        # --------------------------------------------------
        # 1. Build state
        # --------------------------------------------------

        state, memory = ConversationService.build_state(
            db=db,
            session_id=session_id,
            message=message,
        )

        # --------------------------------------------------
        # 2. Execute complete LangGraph workflow
        # --------------------------------------------------

        result = graph.invoke(state)

        # --------------------------------------------------
        # 3. Determine workflow result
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
        # 4. Determine assistant message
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

            if (
                not assistant_message
                and follow_up_questions
            ):
                assistant_message = (
                    follow_up_questions[-1]
                )

        # --------------------------------------------------
        # 5. Update persistent investigation memory
        # --------------------------------------------------

        ConversationService.update_memory(
            db=db,
            memory=memory,
            result=result,
        )

        # --------------------------------------------------
        # 6. Save assistant response
        # --------------------------------------------------

        if assistant_message:

            ChatRepository.save_message(
                db=db,
                session_id=session_id,
                role="assistant",
                message=assistant_message,
            )

        # --------------------------------------------------
        # 7. Build final API response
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


    # ==========================================================
    # STREAMING CHAT
    # ==========================================================

    @staticmethod
    def stream_chat(
        db: Session,
        session_id: str,
        message: str,
    ) -> Generator:

        # --------------------------------------------------
        # 1. Build state
        # --------------------------------------------------

        state, memory = ConversationService.build_state(
            db=db,
            session_id=session_id,
            message=message,
        )

        # --------------------------------------------------
        # 2. Stream LangGraph execution
        # --------------------------------------------------

        final_state = {}

        for event in graph.stream(
            state,
            stream_mode="updates",
        ):

            # Each event contains the node that just ran
            node_name = next(iter(event))

            # Get node-specific user-facing message
            node_message = NODE_MESSAGES.get(
                node_name,
                f"{node_name} completed.",
            )

            # Keep track of the latest state
            node_state = event.get(
                node_name,
                {},
            )

            if isinstance(node_state, dict):
                final_state.update(node_state)

            # Send progress event
            yield {
                "node": node_name,
                "status": "completed",
                "message": node_message,
            }

        # --------------------------------------------------
        # 3. Persist final investigation state
        # --------------------------------------------------

        ConversationService.update_memory(
            db=db,
            memory=memory,
            result=final_state,
        )

        # --------------------------------------------------
        # 4. Save final assistant response
        # --------------------------------------------------

        workflow_status = final_state.get(
            "workflow_status",
            "COMPLETED",
        )

        if workflow_status == "COMPLETED":

            assistant_message = (
                "Root cause analysis completed."
            )

        else:

            assistant_message = final_state.get(
                "assistant_message",
                "",
            )

            follow_up_questions = final_state.get(
                "follow_up_questions",
                [],
            )

            if (
                not assistant_message
                and follow_up_questions
            ):
                assistant_message = (
                    follow_up_questions[-1]
                )

        if assistant_message:

            ChatRepository.save_message(
                db=db,
                session_id=session_id,
                role="assistant",
                message=assistant_message,
            )

        # --------------------------------------------------
        # 5. Send final result
        # --------------------------------------------------

        yield {
            "node": "complete",
            "status": "completed",
            "message": assistant_message,
            "analysis": {
                "root_cause": final_state.get(
                    "root_cause",
                    {},
                ),
                "recommendations": final_state.get(
                    "recommendations",
                    [],
                ),
                "report": final_state.get(
                    "report",
                    "",
                ),
            }
            if workflow_status == "COMPLETED"
            else None,
        }