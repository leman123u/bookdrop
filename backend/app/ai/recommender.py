"""Claude-powered book recommendation engine."""
import json
import logging
from dataclasses import dataclass

import anthropic

from app.core.config import settings

logger = logging.getLogger(__name__)

_client: anthropic.AsyncAnthropic | None = None


def _get_client() -> anthropic.AsyncAnthropic:
    global _client
    if _client is None:
        _client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


_SYSTEM_PROMPT = """You are Bookdrop's recommendation engine. Your job is to suggest books the user will love based on their reading history.

Rules:
- Recommend books the user has NOT already read or shelved.
- Return ONLY a JSON object — no markdown fences, no prose outside the JSON.
- The JSON must match this exact schema:
  {
    "recommendations": [
      {
        "title": "string",
        "author": "string",
        "explanation": "string (1–3 sentences why this book fits this reader)",
        "confidence": "high" | "medium" | "low"
      }
    ]
  }
- Return exactly 5 recommendations, ordered from most to least confident.
- Explanations must reference specific books the user has rated highly.
- Never include books already on the user's shelves."""


@dataclass
class RawRecommendation:
    title: str
    author: str
    explanation: str
    confidence: str


async def get_recommendations(
    read_books: list[dict],
    shelved_titles: set[str],
    mood_prompt: str | None = None,
) -> list[RawRecommendation]:
    """
    Call Claude and return 5 raw recommendations.

    read_books: list of {"title", "author", "rating", "text"} dicts (read shelf only).
    shelved_titles: all titles currently on any shelf (used in prompt to avoid repeats).
    mood_prompt: optional free-text mood/context from the user.
    """
    user_content = _build_user_message(read_books, shelved_titles, mood_prompt)
    result = await _call_claude(user_content)
    return result


def _build_user_message(
    read_books: list[dict],
    shelved_titles: set[str],
    mood_prompt: str | None,
) -> str:
    lines: list[str] = ["Here are the books I've read and rated:\n"]
    for book in read_books:
        rating_stars = "★" * book["rating"] + "☆" * (5 - book["rating"])
        line = f"- {book['title']} by {book['author']} — {rating_stars}"
        if book.get("text"):
            line += f'\n  My note: "{book["text"]}"'
        lines.append(line)

    if shelved_titles:
        lines.append("\nBooks already on my shelves (do not recommend these):")
        for title in sorted(shelved_titles):
            lines.append(f"- {title}")

    if mood_prompt:
        lines.append(f"\nMy current mood / what I'm looking for: {mood_prompt}")

    lines.append("\nPlease give me 5 book recommendations.")
    return "\n".join(lines)


async def _call_claude(user_content: str) -> list[RawRecommendation]:
    client = _get_client()
    for attempt in range(2):
        try:
            response = await client.messages.create(
                model="claude-opus-4-7",
                max_tokens=2048,
                thinking={"type": "adaptive"},
                system=[
                    {
                        "type": "text",
                        "text": _SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=[{"role": "user", "content": user_content}],
            )
            text = _extract_text(response)
            return _parse_response(text)
        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            if attempt == 0:
                logger.warning("Malformed JSON from Claude (attempt 1), retrying: %s", exc)
                continue
            raise RuntimeError("Claude returned malformed JSON after 2 attempts") from exc


def _extract_text(response: anthropic.types.Message) -> str:
    for block in response.content:
        if block.type == "text":
            return block.text
    raise ValueError("No text block in Claude response")


def _parse_response(text: str) -> list[RawRecommendation]:
    text = text.strip()
    # Strip markdown fences if Claude added them despite instructions
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.rsplit("```", 1)[0].strip()

    data = json.loads(text)
    recs = data["recommendations"]
    valid_confidence = {"high", "medium", "low"}
    result: list[RawRecommendation] = []
    for item in recs:
        confidence = item.get("confidence", "medium").lower()
        if confidence not in valid_confidence:
            confidence = "medium"
        result.append(
            RawRecommendation(
                title=str(item["title"]),
                author=str(item["author"]),
                explanation=str(item["explanation"]),
                confidence=confidence,
            )
        )
    return result
