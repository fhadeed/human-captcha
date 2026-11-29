"""Render exact text stimuli as explicit, aligned rows, not Markdown."""
from html import escape


def diagram_markup(diagram):
    # Preserve each original row and all spacing, including multi-grid layouts.
    # Explicit block elements prevent HTML/Markdown newline normalization from
    # flattening the stimulus. Nonbreaking spaces preserve column alignment.
    rows = diagram.split('\n')
    rendered = ''.join(
        '<div class="arc-diagram-row">' +
        escape(row).replace(' ', '&#160;') + '</div>'
        for row in rows
    )
    return ('<div class="arc-diagram"><div class="arc-diagram-content">' +
            rendered + '</div></div>')
