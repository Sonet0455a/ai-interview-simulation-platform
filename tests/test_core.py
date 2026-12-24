import json

import pytest

from config import Settings
from models import ChatTurn, InterviewSession, SessionStatus, Track, PersonaId
from domain_packs import DOMAIN_PACKS
from evaluation import evaluate_answer
from exports import session_json, session_pdf
from ledger import SessionLedger
from personas import board_members, evaluation_rubric
from search_router import SearchUnavailableError, search_track, run_async


def test_all_tracks_have_validated_questions_and_competencies():
    assert len(DOMAIN_PACKS) == 5
    for track, pack in DOMAIN_PACKS.items():
        assert pack.track == track
        assert pack.competencies
        assert pack.questions
        assert all(question.track == track for question in pack.questions)


def test_evaluation_returns_bounded_strict_scores():
    question = DOMAIN_PACKS[Track.UPSC].questions[0]
    score = evaluate_answer(question, "I would consult residents, review the law, and measure outcomes.")
    assert 0 <= score.overall <= 100
    assert 0 <= score.domain_accuracy <= 100
    assert score.feedback


def test_session_ledger_enforces_lifecycle_and_tracks_simulated_fee():
    ledger = SessionLedger()
    session = InterviewSession(track=Track.LEGAL, persona=PersonaId.CHALLENGE)
    ledger.create_session(session)
    ledger.transition(session, SessionStatus.ACTIVE)
    assert "2000" in ledger.to_csv()
    ledger.transition(session, SessionStatus.COMPLETED)
    assert ledger.metrics["completed"] == 1
    try:
        ledger.transition(session, SessionStatus.ACTIVE)
    except ValueError:
        pass
    else:
        raise AssertionError("Completed session must not reactivate")


def test_json_and_pdf_exports_contain_session_report():
    question = DOMAIN_PACKS[Track.LEGAL].questions[0]
    answer = "I would review the text, context, precedent, purpose, and authority."
    session = InterviewSession(track=Track.LEGAL, persona=PersonaId.BALANCED)
    session.turns.append(
        ChatTurn(
            question=question,
            answer=answer,
            evaluation=evaluate_answer(question, answer),
        )
    )
    exported = json.loads(session_json(session))
    assert exported["track"] == Track.LEGAL.value
    assert len(exported["turns"]) == 1
    assert session_pdf(session).startswith(b"%PDF")


def test_live_search_requires_a_configured_provider():
    config = Settings(
        tavily_api_key=None,
        serpapi_api_key=None,
        google_api_key=None,
        google_cse_id=None,
    )
    with pytest.raises(SearchUnavailableError, match="Live search is not configured"):
        run_async(search_track(Track.BANKING, config=config))


def test_upsc_panel_and_evaluation_rubric_are_track_specific():
    panel = board_members(Track.UPSC, PersonaId.BALANCED)
    criteria = evaluation_rubric(Track.UPSC)
    assert "UPSC Board Chair" in panel
    assert "Constitutional Affairs Assessor" in panel
    assert "Ethics and Situational Judgment Assessor" in panel
    assert sum(weight for _, weight in criteria) == 100
    assert any("Public-service orientation" in criterion for criterion, _ in criteria)
