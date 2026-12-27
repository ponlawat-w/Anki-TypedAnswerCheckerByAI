import json
import os

DEFAULT_PROMPT: str = json.load(
    open(os.path.join(os.path.dirname(__file__), "config.json"))
)["prompts"]["default"]

CARD_NOTATION_TEMPLATE: str = (
    "\n\nHow to read the notation in this learner's card text, as explained by the learner:\n"
    '{cardNotation}'
)


def buildCardNotationBlock(cardNotation: str) -> str:
    """The learner's notation guide as a prompt block, or an empty string when there is none."""
    guide = cardNotation.strip()
    return CARD_NOTATION_TEMPLATE.format(cardNotation = guide) if guide else ''
