import re
from app.config import settings

_single_word_patterns = None
_phrase_patterns = None

def _compile_patterns():
    global _single_word_patterns, _phrase_patterns
    single_words = []
    phrases = []
    for item in settings.FORBIDDEN_WORDS:
        if ' ' in item.strip():
            phrases.append(re.escape(item).strip())
        else:
            single_words.append(re.escape(item))
    if single_words:
        _single_word_patterns = re.compile(r'\b(' + '|'.join(single_words) + r')\b', re.IGNORECASE)
    else:
        _single_word_patterns = None
    if phrases:
        _phrase_patterns = re.compile('(' + '|'.join(phrases) + ')', re.IGNORECASE)
    else:
        _phrase_patterns = None

def is_text_valid(text: str) -> bool:
    """
    Returns True if the text contains no forbidden words or phrases.
    """
    if _single_word_patterns is None and _phrase_patterns is None:
        _compile_patterns()
    if _single_word_patterns and _single_word_patterns.search(text):
        return False
    if _phrase_patterns and _phrase_patterns.search(text):
        return False
    return True
