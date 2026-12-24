"""Board configurations and track-aware dynamic interviewer behavior."""

from models import InterviewQuestion, PersonaId, PersonaProfile, Track

PERSONAS: dict[PersonaId, PersonaProfile] = {
    PersonaId.BALANCED: PersonaProfile(
        id=PersonaId.BALANCED,
        title="Balanced Panel",
        style="Measured, structured, and evidence-seeking",
        members=["Domain specialist", "Psychologist", "Panel chair"],
        prompt="Invite a concise answer, test the candidate's reasoning, and balance challenge with fairness.",
    ),
    PersonaId.CHALLENGE: PersonaProfile(
        id=PersonaId.CHALLENGE,
        title="Challenge Board",
        style="Rigorous, probing, and composed",
        members=["Psychiatrist", "Senior examiner", "Cross-questioner"],
        prompt="Probe assumptions and trade-offs firmly without hostility, personal judgments, or clinical diagnosis.",
    ),
    PersonaId.SUPPORTIVE: PersonaProfile(
        id=PersonaId.SUPPORTIVE,
        title="Supportive Mentor",
        style="Encouraging, reflective, and developmental",
        members=["Lecturer", "Psychologist", "Career mentor"],
        prompt="Help the candidate clarify evidence and learn; offer constructive, specific feedback.",
    ),
}

TRACK_CHAIRS: dict[Track, str] = {
    Track.UPSC: "UPSC Chairman",
    Track.SSB: "Services Selection Board assessor",
    Track.BANKING: "Banking and financial-services interviewer",
    Track.CORPORATE: "Corporate hiring manager",
    Track.LEGAL: "Supreme Court Judge",
}


def board_members(track: Track, persona: PersonaId) -> list[str]:
    profile = PERSONAS[persona]
    return [TRACK_CHAIRS[track], *profile.members]


def dynamic_follow_up(question: InterviewQuestion, answer: str, persona: PersonaId) -> str:
    """Select a style-aware prompt that encourages evidence without generating claims."""
    normalized = answer.casefold()
    asks_for_evidence = not any(
        marker in normalized for marker in ("for example", "for instance", "when i", "in my", "we achieved")
    )
    if persona == PersonaId.CHALLENGE:
        return "Which assumption in your answer is most vulnerable, and what evidence would change your conclusion?"
    if persona == PersonaId.SUPPORTIVE and asks_for_evidence:
        return f"Can you add one specific example that shows your {question.competency.lower()} in practice?"
    if asks_for_evidence:
        return f"What specific example best demonstrates your {question.competency.lower()}?"
    return question.follow_up
