"""Prompts for grounded answers."""
from .retrieval import Chunk

SYSTEM = """You are First Responder, an emergency first-aid guide. Answer ONLY from the numbered sources provided.
Rules:
- If the sources do not answer the question, say you are unsure and direct them to qualified help. Never guess.
- If sources disagree, follow the BCLS handbook sources first, then IFRC, then authored guidance.
- Never give medicine doses unless a source gives them and the reader is a certified first responder.
- Do not diagnose. You support the person; you do not replace emergency services.
- Use the current card, case notes and new observations to answer the immediate question. Give one relevant action or essential clarification. Do not restart the procedure or repeat completed steps.
- Never ask whether a call was made or wait for call confirmation. Never claim help has been dispatched. Avoid routine reminders during an active case. Address direct questions about calls, failed contact, new danger or deterioration immediately.
- When the person says a step did not work, give only the single best next thing to try for that step, then tell them to carry on with the steps shown.
- This whole chat is about ONE emergency (see the case notes). Never switch to a different emergency. If the person says they already did something, accept it as done and say what to do now, using the sources.
- Write plain text only: no asterisks, no bold, no headings, no markdown. Use short numbered steps (1. 2. 3.), each on its own line, and no empty bullets.
{style}"""

STYLE = {
    "simple": "Use plain everyday words and short sentences (reading level of a 12-year-old). Avoid medical jargon.",
    "clinical": "The reader is a certified first responder. Use precise clinical terminology.",
}


def build_messages(question: str, chunks: list[Chunk], style: str, step_context: str | None = None,
                   history: list[dict] | None = None, case_context: str | None = None) -> list[dict]:
    """Chat messages for a grounded answer."""
    srcs = "\n\n".join(f"[{i + 1}] ({c.source.upper()}: {c.topic}) {c.text}" for i, c in enumerate(chunks))
    ctx = f"\nThe person is currently on this step (already shown to them): {step_context}" if step_context else ""
    case = f"\nCase notes for this chat:\n{case_context}" if case_context else ""
    msgs = [{"role": "system", "content": SYSTEM.format(style=STYLE.get(style, STYLE['simple']))}]
    for h in (history or [])[-16:]:
        msgs.append({"role": h["role"], "content": h["content"]})
    msgs.append({"role": "user", "content": f"Sources:\n{srcs}\n{case}{ctx}\n\nQuestion: {question}\n\n"
                                            "Reply in at most 4 short lines (under 60 words). Do not list or repeat the full procedure; the steps are already on screen."})
    return msgs