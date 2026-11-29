"""Accessible, dependency-free visualizations of a completed comparison."""
from html import escape

OUTCOMES = (
    ('both_correct', 'Both correct', 'shared'),
    ('human_only', 'Human only correct', 'human'),
    ('ai_only', 'AI only correct', 'ai'),
    ('both_wrong', 'Neither correct', 'neither'),
)


def visualization_data(result):
    """Derive visual encodings from answer choices, never from score gaps."""
    rows = [dict(number=i, **row) for i, row in enumerate(result['rows'], 1)]
    categories = []
    for name in ('Visual & attention', 'Logic & numbers', 'Language & context'):
        if name in result['categories']:
            s = result['categories'][name]
            categories.append(dict(name=name, **s))
    for name, s in result['categories'].items():
        if not any(c['name'] == name for c in categories):
            categories.append(dict(name=name, **s))
    counts = {k: sum(r['outcome'] == k for r in rows) for k, _, _ in OUTCOMES}
    return dict(rows=rows, categories=categories, counts=counts, total=len(rows),
                different=sum(r['different'] for r in rows))


def divergence_chart(data):
    """One square segment per actual question, colored by agreement."""
    total = data['total']
    different = data['different']
    rows = []
    for c in data['categories']:
        items = [r for r in data['rows'] if r['category'] == c['name']]
        cells = ''.join(f'<div class="viz-segment {"different" if r["different"] else "same"}" '
                        f'title="Q{r["number"]}: {"Different" if r["different"] else "Same"} answer">'
                        f'Q{r["number"]} &nbsp; {"≠" if r["different"] else "="}</div>' for r in items)
        rows.append(f'<div class="viz-category"><div class="viz-row-label"><strong>{escape(c["name"])}</strong>'
                    f'<span>{c["different"]}/{c["total"]} different · {100*c["different"]/c["total"]:.0f}%</span></div>'
                    f'<div class="viz-segments">{cells}</div></div>')
    return ('<section class="viz-panel" aria-label="Answer divergence by category">'
            '<div class="viz-eyebrow">01 / ANSWER DIVERGENCE</div>'
            f'<div class="viz-feature"><strong>{100*different/total:.0f}%</strong><div><b>Answers out of sync</b>'
            f'<p>{different} of {total} answers differed; {total-different} matched.</p></div></div>'
            '<div class="viz-legend"><span><i class="viz-swatch different"></i>≠ Different answer</span>'
            '<span><i class="viz-swatch same"></i>= Same answer</span></div>' + ''.join(rows) +
            '<p class="viz-note">Each segment represents one question. Different answers do not necessarily mean different accuracy.</p></section>')


def answer_matrix(data, questions):
    """A question-level answer map, with actual choices and correctness."""
    body = []
    for row, q in zip(data['rows'], questions):
        h, a = row['human'], row['ai']
        def answer_cell(choice):
            correct = choice == q['answer']
            status = 'Correct' if correct else 'Incorrect'
            option = escape(str(q['options'][choice]), quote=True)
            return (f'<td><span class="viz-answer {"correct" if correct else "incorrect"}" '
                    f'title="{option}: {status}" aria-label="{chr(65+choice)}: {option}, {status}">'
                    f'{chr(65+choice)} <span aria-hidden="true">{"✓" if correct else "×"}</span></span></td>')
        diff = row['different']
        body.append(f'<tr><th scope="row"><span class="viz-qnum">Q{row["number"]}</span>'
                    f'<span>{escape(row["kind"])}</span></th>{answer_cell(h)}{answer_cell(a)}'
                    f'<td><span class="viz-match {"different" if diff else "same"}">'
                    f'{"≠ Different" if diff else "= Same"}</span></td></tr>')
    return ('<section class="viz-panel" aria-label="Question by question comparison">'
            '<div class="viz-eyebrow">02 / ANSWER MAP</div><h3>Same questions, different choices</h3>'
            '<p class="viz-note">Letters are the selected options. ✓ correct · × incorrect. The last column shows agreement independently of correctness.</p>'
            '<div class="viz-table-wrap"><table class="viz-table"><thead><tr><th scope="col">Challenge</th>'
            '<th scope="col" class="human-label">Human</th><th scope="col" class="ai-label">AI</th>'
            '<th scope="col">Agreement</th></tr></thead><tbody>' + ''.join(body) + '</tbody></table></div></section>')


def outcome_chart(data):
    """Show the overlap of correct answers and unique successes."""
    n = data['total']
    counts = data['counts']
    rows = []
    def bar(counts, total):
        return '<div class="viz-stack">' + ''.join(
            f'<div class="{color}" style="flex:{counts[k]}" title="{label}: {counts[k]} of {total}">'
            f'<span>{counts[k]}</span></div>' for k,label,color in OUTCOMES if counts[k]) + '</div>'
    for c in data['categories']:
        rows.append(f'<div class="viz-category"><div class="viz-row-label"><strong>{escape(c["name"])}</strong>'
                    f'<span>{c["total"]} questions</span></div>{bar(c,c["total"])}</div>')
    legend = ''.join(f'<div class="viz-outcome"><i class="viz-swatch {color}"></i>'
                     f'<div><b>{counts[k]}</b> <span>{label}</span></div></div>' for k,label,color in OUTCOMES)
    human_only, ai_only = counts['human_only'], counts['ai_only']
    solved = n - counts['both_wrong']
    if human_only and ai_only:
        interpretation = 'Each found a correct answer the other missed. Comparing the two responses may help surface useful alternatives.'
    elif human_only:
        interpretation = 'Human review surfaced correct answers the AI missed; the AI had no unique correct answers in this set.'
    elif ai_only:
        interpretation = 'The AI surfaced correct answers the human missed; the human had no unique correct answers in this set.'
    else:
        interpretation = 'Neither found a unique correct answer in this set.'
    return ('<section class="viz-panel" aria-label="Shared and unique correct answers">'
            '<div class="viz-eyebrow">03 / COMPLEMENTARY OUTCOMES</div><h3>What did each perspective contribute?</h3>'
            f'<div class="viz-row-label"><strong>All questions</strong><span>{n} questions</span></div>{bar(counts,n)}'
            f'<div class="viz-outcomes">{legend}</div>' + ''.join(rows) +
            f'<div class="viz-insight"><b>At least one answered correctly on {solved} of {n} questions.</b>'
            f'<p>{interpretation} This is observed coverage, not a method for automatically choosing the correct answer.</p></div>'
            '</section>')


def render_visualizations(result, questions):
    data = visualization_data(result)
    return divergence_chart(data), answer_matrix(data, questions), outcome_chart(data)
