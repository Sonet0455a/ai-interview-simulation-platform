"""In-session interview ledger, metrics, and CSV export."""

from __future__ import annotations

import csv
import io

from models import InterviewSession, LedgerEvent, SessionStatus


class SessionLedger:
    def __init__(self) -> None:
        self.events: list[LedgerEvent] = []
        self.sessions: list[InterviewSession] = []

    def create_session(self, session: InterviewSession) -> None:
        self.sessions.append(session)
        self._record(session, "session_created", 0)

    def transition(self, session: InterviewSession, status: SessionStatus) -> None:
        session.transition(status)
        self._record(session, f"session_{status.value}", session.fee_inr if status == SessionStatus.ACTIVE else 0)

    def _record(self, session: InterviewSession, event: str, amount: int) -> None:
        self.events.append(
            LedgerEvent(session_id=session.id, event=event, amount_inr=amount, status=session.status)
        )

    @property
    def metrics(self) -> dict[str, int | float]:
        completed = [item for item in self.sessions if item.status == SessionStatus.COMPLETED]
        totals = [
            turn.evaluation.overall
            for session in completed
            for turn in session.turns
        ]
        return {
            "sessions": len(self.sessions),
            "completed": len(completed),
            "simulated_fees_inr": sum(item.fee_inr for item in completed),
            "average_score": round(sum(totals) / len(totals), 1) if totals else 0.0,
        }

    def to_csv(self) -> str:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=["session_id", "event", "amount_inr", "status", "timestamp"])
        writer.writeheader()
        for event in self.events:
            writer.writerow(
                {
                    "session_id": event.session_id,
                    "event": event.event,
                    "amount_inr": event.amount_inr,
                    "status": event.status.value,
                    "timestamp": event.timestamp.isoformat(),
                }
            )
        return output.getvalue()
