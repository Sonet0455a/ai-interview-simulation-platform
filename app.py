"""Streamlit entry point for Interview Studio."""

from __future__ import annotations

import streamlit as st

from config import settings
from domain_packs import DOMAIN_PACKS
from evaluation import evaluate_answer
from exports import session_json, session_pdf
from ledger import SessionLedger
from models import ChatTurn, InterviewQuestion, InterviewSession, PersonaId, SessionStatus
from personas import PERSONAS, board_members, dynamic_follow_up, evaluation_rubric
from search_router import SearchUnavailableError, run_async, search_track

st.set_page_config(page_title=settings.app_title, page_icon="🎙️", layout="wide")
st.title("🎙️ Interview Studio")
st.caption("Practice structured interviews across five tracks with explainable scoring and optional live research.")

if "ledger" not in st.session_state:
    st.session_state.ledger = SessionLedger()
if "session" not in st.session_state:
    st.session_state.session = None
if "next_question" not in st.session_state:
    st.session_state.next_question = None
if "search_results" not in st.session_state:
    st.session_state.search_results = []

with st.sidebar:
    st.header("Interview setup")
    available_tracks = [pack.track for pack in DOMAIN_PACKS.values()]
    track = st.selectbox(
        "Exam / career track",
        available_tracks,
        format_func=lambda item: item.value,
    )
    persona_id = PersonaId(
        st.selectbox("Board persona", [item.value for item in PersonaId])
    )
    st.caption(f"**Board:** {', '.join(board_members(track, persona_id))}")
    st.caption(PERSONAS[persona_id].style + ".")
    page = st.radio("Navigate", ["Overview", "Interview", "History"], horizontal=False)
    st.divider()
    st.caption("Session fee is a ₹2,000 simulation ledger entry only. No payment is collected.")
    if st.button("Start new session", type="primary", use_container_width=True):
        current = st.session_state.session
        if current and current.status == SessionStatus.ACTIVE:
            st.session_state.ledger.transition(current, SessionStatus.CANCELLED)
        session = InterviewSession(track=track, persona=persona_id)
        st.session_state.ledger.create_session(session)
        st.session_state.ledger.transition(session, SessionStatus.ACTIVE)
        st.session_state.session = session
        st.session_state.next_question = DOMAIN_PACKS[track].questions[0]
        st.session_state.search_results = []
        st.rerun()

session: InterviewSession | None = st.session_state.session

if page == "Overview":
    pack = DOMAIN_PACKS[track]
    st.subheader(f"{track.value} preparation")
    st.write(pack.summary)
    left, right = st.columns(2)
    with left:
        st.markdown("**Mock board panel**")
        for member in board_members(track, persona_id):
            st.markdown(f"- {member}")
        st.markdown("**Competency framework**")
        for competency in pack.competencies:
            st.markdown(f"- {competency}")
        st.markdown("**Evaluation rubric**")
        for criterion, weight in evaluation_rubric(track):
            st.markdown(f"- {criterion}: {weight}%")
        st.markdown("**Board prompt**")
        st.write(PERSONAS[persona_id].prompt)
    with right:
        metrics = st.session_state.ledger.metrics
        st.metric("Practice sessions", metrics["sessions"])
        st.metric("Completed sessions", metrics["completed"])
        st.metric("Average score", f"{metrics['average_score']}/100")
        st.info("Scoring is deterministic coaching feedback, not a hiring decision or professional assessment.")
    st.markdown("### Track question bank")
    for item in pack.questions:
        with st.expander(item.competency):
            st.write(item.prompt)
            st.caption("Follow-up: " + item.follow_up)

elif page == "Interview":
    st.subheader("Live interview")
    if not session or session.status != SessionStatus.ACTIVE:
        st.info("Start a new session from the sidebar to begin.")
    else:
        st.caption(f"{session.track.value} · {session.persona.value} · Simulation ledger: ₹{session.fee_inr}")
        if st.session_state.search_results:
            with st.expander("Current live research sources", expanded=False):
                for source in st.session_state.search_results:
                    st.markdown(f"- [{source.title}]({source.url}) — {source.snippet}")
        current_question = st.session_state.next_question
        if current_question is None:
            st.success("All six interview prompts are complete. Complete the session to save it to history.")
        else:
            is_new_question = isinstance(current_question, InterviewQuestion)
            prompt = current_question.prompt if is_new_question else current_question
            st.markdown(f"**{'Board question' if is_new_question else 'Board follow-up'}:** {prompt}")
            with st.form(f"answer_form_{len(session.turns)}", clear_on_submit=True):
                answer = st.text_area("Your response", height=180, max_chars=5000)
                submitted = st.form_submit_button("Submit response")
            if submitted:
                if not answer.strip():
                    st.error("Please enter a response before submitting.")
                else:
                    if is_new_question:
                        question = current_question
                    else:
                        question = session.turns[-1].question.model_copy(update={"prompt": prompt})
                    sources = st.session_state.search_results
                    result = evaluate_answer(question, answer, sources)
                    session.turns.append(
                        ChatTurn(question=question, answer=answer, evaluation=result, sources=sources)
                    )
                    turn_count = len(session.turns)
                    if turn_count >= 6:
                        st.session_state.next_question = None
                    elif turn_count % 2:
                        st.session_state.next_question = dynamic_follow_up(question, answer, session.persona)
                    else:
                        bank = DOMAIN_PACKS[session.track].questions
                        st.session_state.next_question = bank[min(turn_count // 2, len(bank) - 1)]
                    st.session_state.search_results = []
                    st.rerun()

        if session.turns:
            st.markdown("### Scorecard")
            latest = session.turns[-1].evaluation
            score_cols = st.columns(5)
            for column, label, value in zip(
                score_cols,
                ("Overall", "Competency", "Domain", "Composure", "Grounding"),
                (latest.overall, latest.competency, latest.domain_accuracy, latest.composure, latest.grounding_precision),
            ):
                column.metric(label, f"{value}/100")
            st.progress(latest.overall / 100)
            st.write(latest.feedback)
            with st.expander("Previous turns"):
                for index, turn in enumerate(session.turns, start=1):
                    st.markdown(f"**{index}. {turn.question.prompt}**")
                    st.write(turn.answer)
                    st.caption(f"Overall: {turn.evaluation.overall}/100")

        search_col, action_col = st.columns(2)
        with search_col:
            if st.button("Fetch live track research", disabled=current_question is None):
                try:
                    query = DOMAIN_PACKS[session.track].search_hint
                    result = run_async(search_track(session.track, query))
                    st.session_state.search_results = result.sources
                    st.success(f"Loaded {len(result.sources)} sources via {result.provider}.")
                    st.rerun()
                except SearchUnavailableError as exc:
                    st.error(str(exc))
                except RuntimeError as exc:
                    st.error(f"Search could not run: {exc}")
        with action_col:
            if st.button("Complete interview", disabled=not session.turns):
                st.session_state.ledger.transition(session, SessionStatus.COMPLETED)
                st.session_state.next_question = None
                st.success("Interview completed. Your history and exports are available on the History page.")
                st.rerun()

elif page == "History":
    st.subheader("Session history and exports")
    sessions = st.session_state.ledger.sessions
    if not sessions:
        st.info("No sessions yet. Start an interview to create your first session.")
    else:
        for item in reversed(sessions):
            title = f"{item.track.value} · {item.status.value} · {item.created_at:%Y-%m-%d %H:%M}"
            with st.expander(title):
                st.write(f"Board: {item.persona.value} · Turns: {len(item.turns)} · Simulation fee: ₹{item.fee_inr}")
                if item.turns:
                    average = sum(turn.evaluation.overall for turn in item.turns) / len(item.turns)
                    st.metric("Average session score", f"{average:.1f}/100")
                st.download_button(
                    "Download JSON",
                    data=session_json(item),
                    file_name=f"interview-{item.id}.json",
                    mime="application/json",
                    key=f"json-{item.id}",
                )
                st.download_button(
                    "Download PDF",
                    data=session_pdf(item),
                    file_name=f"interview-{item.id}.pdf",
                    mime="application/pdf",
                    key=f"pdf-{item.id}",
                )
        st.download_button(
            "Export session ledger CSV",
            data=st.session_state.ledger.to_csv(),
            file_name="interview-ledger.csv",
            mime="text/csv",
        )
