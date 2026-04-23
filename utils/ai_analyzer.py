"""Claude API integration for AI-powered trend analysis."""
import os
import anthropic

_client = None

def get_client():
    global _client
    if _client is None:
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        _client = anthropic.Anthropic(api_key=key)
    return _client


def analyze_trends(trends: list[dict], query: str) -> str:
    """Generate strategic analysis of selected trends for a given query."""
    trend_text = "\n\n".join(
        f"**{t['title']}** ({t['category']}, Signal Strength: {t['signal_strength']}/5)\n"
        f"{t['description']}\nImplication: {t['implication']}"
        for t in trends
    )

    prompt = f"""You are a senior HR technology strategist and UX researcher at a Fortune 500 company.
You are analyzing digital workplace trends to inform product roadmap decisions for the Employee Success organization.

TRENDS DATA:
{trend_text}

STRATEGIC QUESTION:
{query}

Provide a concise, executive-ready response (3-5 bullet points or 2-3 short paragraphs).
Focus on actionable recommendations for an ES Product Management team.
Reference specific trends from the data. Be direct and opinionated."""

    try:
        message = get_client().messages.create(
            model="claude-sonnet-4-6",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text
    except Exception as e:
        return f"⚠ AI analysis unavailable: {str(e)}\n\nSet your ANTHROPIC_API_KEY environment variable to enable this feature."


def generate_big_bet(trends: list[dict], function: str) -> str:
    """Generate a 'big bet' strategic opportunity from trends for a given function."""
    trend_titles = [t["title"] for t in trends[:5]]

    prompt = f"""You are advising the Employee Success (HR) Product Management team at Salesforce.
Based on these digital workplace trends:
{chr(10).join(f"- {t}" for t in trend_titles)}

Generate ONE bold, specific "big bet" strategic opportunity for the {function} function.
Structure your response as:
**Bet:** [1-sentence description of the initiative]
**Why now:** [1-2 sentences on timing/market forces]
**Expected impact:** [1-2 sentences on business/employee outcome]
**First 90-day action:** [concrete first step]

Be specific, ambitious, and grounded in the trend data."""

    try:
        message = get_client().messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text
    except Exception as e:
        return f"⚠ AI unavailable: {str(e)}"
