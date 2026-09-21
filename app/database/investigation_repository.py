from sqlalchemy.orm import Session

from app.database.models import InvestigationMemory


class InvestigationRepository:

    @staticmethod
    def get_memory(
        db: Session,
        session_id: str,
    ):

        return (
            db.query(InvestigationMemory)
            .filter(
                InvestigationMemory.session_id == session_id
            )
            .first()
        )

    @staticmethod
    def create_memory(
        db: Session,
        session_id: str,
    ):

        memory = InvestigationMemory(
            session_id=session_id
        )

        db.add(memory)
        db.commit()
        db.refresh(memory)

        return memory

    @staticmethod
    def update_memory(
        db: Session,
        memory,
    ):

        db.add(memory)
        db.commit()
        db.refresh(memory)

        return memory

    @staticmethod
    def delete_memory(
        db: Session,
        session_id: str,
    ):

        (
            db.query(InvestigationMemory)
            .filter(
                InvestigationMemory.session_id == session_id
            )
            .delete()
        )

        db.commit()


    @staticmethod
    def update_rca_state(
            db,
            memory,
            result,
        ):

            memory.hypotheses = result.get(
                "hypotheses",
                []
            )

            memory.evidence_requirements = result.get(
                "evidence_requirements",
                []
            )

            memory.logs = result.get(
                "logs",
                []
            )

            memory.validated_hypotheses = result.get(
                "validated_hypotheses",
                []
            )

            memory.root_cause = result.get(
                "root_cause",
                {}
            )

            memory.recommendations = result.get(
                "recommendations",
                []
            )

            memory.report = result.get(
                "report",
                ""
            )

            db.add(memory)
            db.commit()
            db.refresh(memory)

            return memory