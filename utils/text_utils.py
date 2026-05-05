"""Shared text sanitization for all report text (web UI and PDF)."""
import re as _re

# Characters outside Latin-1 (U+00FF) that Helvetica/WinAnsiEncoding cannot render.
# Mapped to their closest ASCII equivalent so PDF output stays clean.
_PDF_REPLACEMENTS = {
    '…': '...',   # HORIZONTAL ELLIPSIS
    '—': '-',     # EM DASH
    '–': '-',     # EN DASH
    '‘': "'",     # LEFT SINGLE QUOTATION MARK
    '’': "'",     # RIGHT SINGLE QUOTATION MARK
    '“': '"',     # LEFT DOUBLE QUOTATION MARK
    '”': '"',     # RIGHT DOUBLE QUOTATION MARK
    '•': '-',     # BULLET
    '‣': '>',     # TRIANGULAR BULLET
    '→': '->',    # RIGHT ARROW
    '←': '<-',    # LEFT ARROW
    '⇒': '=>',    # RIGHT DOUBLE ARROW
    '·': '.',     # MIDDLE DOT
    ' ': ' ',     # NON-BREAKING SPACE
    ' ': ' ',     # NARROW NO-BREAK SPACE (common in LLM output)
    '−': '-',     # MINUS SIGN
    '×': 'x',     # MULTIPLICATION SIGN
    '÷': '/',     # DIVISION SIGN
    '≈': '~',     # ALMOST EQUAL TO
    '≠': '!=',    # NOT EQUAL TO
    '≤': '<=',    # LESS-THAN OR EQUAL TO
    '≥': '>=',    # GREATER-THAN OR EQUAL TO
    '′': "'",     # PRIME
    '�': '?',     # REPLACEMENT CHARACTER (already-corrupted data)
}


def strip_markdown(text: str) -> str:
    """Remove Markdown markers so plain-text renderers (web UI, PDF) show clean text."""
    if not text:
        return '' if text is None else text
    s = str(text)
    s = _re.sub(r'\*\*(.+?)\*\*', r'\1', s)    # **bold** -> bold
    s = _re.sub(r'\*([^*\n]+)\*', r'\1', s)     # *italic* -> italic
    s = _re.sub(r'`([^`\n]+)`', r'\1', s)       # `code` -> code
    s = _re.sub(r'#{1,6}\s+', '', s)            # ## heading -> heading
    return s


def normalize_unicode(text: str) -> str:
    """Replace non-Latin-1 Unicode chars with ASCII equivalents for PDF safety.

    Prevents black-square glyphs when Helvetica (WinAnsiEncoding) encounters
    characters outside its glyph set.
    """
    if not text:
        return '' if text is None else text
    s = str(text)
    for char, repl in _PDF_REPLACEMENTS.items():
        s = s.replace(char, repl)
    # Encode to latin-1; any char still outside U+00FF becomes '?'
    return s.encode('latin-1', errors='replace').decode('latin-1')
