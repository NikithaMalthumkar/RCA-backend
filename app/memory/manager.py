from app.memory.models import InvestigationMemory


class MemoryManager:

    @staticmethod
    def merge(
        current_memory: InvestigationMemory,
        parser_output: dict,
    ) -> InvestigationMemory:

        updates = parser_output

        for field, value in updates.items():

            if value is None:
                continue

            if hasattr(current_memory, field):

                setattr(
                    current_memory,
                    field,
                    value,
                )

        return current_memory