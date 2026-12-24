"""JSON and PDF interview-history exports."""

from __future__ import annotations

from io import BytesIO

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from models import InterviewSession


def session_json(session: InterviewSession) -> str:
    return session.model_dump_json(indent=2)


def session_pdf(session: InterviewSession) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    x, y = 52, height - 52
    pdf.setTitle(f"Interview session {session.id}")

    def line(text: str, *, leading: int = 15) -> None:
        nonlocal y
        if y < 64:
            pdf.showPage()
            y = height - 52
        pdf.drawString(x, y, text[:110])
        y -= leading

    line("Interview Studio — Session Report", leading=24)
    line(f"Track: {session.track.value}")
    line(f"Board: {session.persona.value}")
    line(f"Status: {session.status.value}")
    line(f"Started: {session.created_at.isoformat()}")
    line(f"Simulation fee (not a payment): INR {session.fee_inr}")
    line("")
    for index, turn in enumerate(session.turns, start=1):
        line(f"Turn {index} — {turn.question.competency}")
        line(f"Question: {turn.question.prompt}", leading=18)
        line(f"Answer: {turn.answer}", leading=18)
        line(
            "Scores: overall {0}, competency {1}, domain {2}, composure {3}, grounding {4}".format(
                turn.evaluation.overall,
                turn.evaluation.competency,
                turn.evaluation.domain_accuracy,
                turn.evaluation.composure,
                turn.evaluation.grounding_precision,
            ),
            leading=18,
        )
        line(f"Feedback: {turn.evaluation.feedback}", leading=18)
        for source in turn.sources:
            line(f"Source: {source.title} — {source.url}", leading=18)
    pdf.save()
    return buffer.getvalue()
