import html
import re
import unicodedata

from anki.cards import Card

ANSWER_SEPARATOR_PATTERN: re.Pattern = re.compile(r'<hr[^>]*id\s*=\s*["\']?answer["\']?[^>]*>', re.IGNORECASE)
TYPE_ANSWER_PATTERN: re.Pattern = re.compile(r'\[\[type:(.+?)\]\]')
MEDIA_TAG_PATTERN: re.Pattern = re.compile(r'\[(?:sound|anki:[a-z]+)[^\]]*\]')
RUBY_READING_PATTERN: re.Pattern = re.compile(r'<rt\b[^>]*>(.*?)</rt>', re.DOTALL | re.IGNORECASE)
HIDDEN_ELEMENT_PATTERN: re.Pattern = re.compile(
    r'<(style|script)\b[^>]*>.*?</\1>',
    re.DOTALL | re.IGNORECASE,
)
LINE_BREAK_TAG_PATTERN: re.Pattern = re.compile(
    r'</?(?:br|blockquote|dd|div|dl|dt|h[1-6]|hr|li|ol|p|pre|table|tr|ul)\b[^>]*>',
    re.IGNORECASE,
)
TAG_PATTERN: re.Pattern = re.compile(r'<[^>]+>')
COLLAPSIBLE_SPACE_PATTERN: re.Pattern = re.compile(r'[^\S\n\u3000]+')
LINE_BOUNDARY_PATTERN: re.Pattern = re.compile(r'\s*\n\s*')


def stripHtml(text: str) -> str:
    """Plain text with one line per HTML line; ideographic spaces are kept."""
    text = HIDDEN_ELEMENT_PATTERN.sub('', text)
    text = text.replace('\r', ' ').replace('\n', ' ')
    text = LINE_BREAK_TAG_PATTERN.sub('\n', text)
    text = html.unescape(TAG_PATTERN.sub('', text))
    text = COLLAPSIBLE_SPACE_PATTERN.sub(' ', text)
    return LINE_BOUNDARY_PATTERN.sub('\n', text).strip()


def normalizeText(text: str) -> str:
    """Single-line text for comparing answers: like Anki, a line break counts as a space."""
    text = unicodedata.normalize('NFC', stripHtml(text))
    return re.sub(r'\s+', ' ', text).strip()


def truncateText(text: str, maxLength: int) -> str:
    if len(text) <= maxLength:
        return text
    return text[:maxLength].rstrip() + '…'


def _typeAnswerFieldValue(card: Card, fieldSpecification: str) -> str:
    # "cloze:Text" answers are already revealed in the rendered answer.
    if fieldSpecification.startswith('cloze:'):
        return ''
    fieldName = fieldSpecification.split(':', 1)[1] if ':' in fieldSpecification else fieldSpecification
    try:
        return card.note()[fieldName]
    except Exception:
        return ''


def _formatRubyReading(match: re.Match) -> str:
    reading = stripHtml(match.group(1))
    return f' ({reading})' if reading else ''


def _cleanRenderedText(renderedHtml: str) -> str:
    renderedHtml = MEDIA_TAG_PATTERN.sub('', renderedHtml)
    renderedHtml = RUBY_READING_PATTERN.sub(_formatRubyReading, renderedHtml)
    return unicodedata.normalize('NFC', stripHtml(renderedHtml))


def _dropRepeatedQuestion(answerLines: list[str], questionLines: list[str]) -> list[str]:
    remainingAnswerLines = list(answerLines)
    remainingQuestionLines = list(questionLines)
    while remainingAnswerLines and remainingAnswerLines[0] in remainingQuestionLines:
        remainingQuestionLines.remove(remainingAnswerLines.pop(0))
    return remainingAnswerLines or answerLines


def _dropRepeatedLines(lines: list[str]) -> list[str]:
    uniqueLines = list(dict.fromkeys(lines))
    return [
        line for line in uniqueLines
        if not any(otherLine.startswith(f'{line} (') for otherLine in uniqueLines)
    ]


def getCardQuestionText(card: Card) -> str:
    return _cleanRenderedText(TYPE_ANSWER_PATTERN.sub('', card.question()))


def getCardAnswerText(card: Card) -> str:
    """The answer side without the question it repeats, and with each line only once."""
    answerParts = ANSWER_SEPARATOR_PATTERN.split(card.answer(), maxsplit = 1)
    answerHtml = TYPE_ANSWER_PATTERN.sub(
        lambda match: ' ' + _typeAnswerFieldValue(card, match.group(1)) + ' ',
        answerParts[-1],
    )
    answerLines = _cleanRenderedText(answerHtml).split('\n')
    if len(answerParts) == 1:
        answerLines = _dropRepeatedQuestion(answerLines, getCardQuestionText(card).split('\n'))
    return '\n'.join(_dropRepeatedLines(answerLines))
