"""Descriptive, deterministic inferences from one completed game.

Agreement and correctness are separate. No extra model call is required.
"""
from fractions import Fraction

FOCUS = {
    'Visual & attention': 'symbol precision, spatial transformations and attention to detail',
    'Logic & numbers': 'calculation, formal reasoning and numerical intuition',
    'Language & context': 'wording, context, interpretation and everyday reasoning',
}
ORDER = ('Visual & attention', 'Logic & numbers', 'Language & context')


def summarize(result, simulated=False):
    """Return category evidence, ranked divergence and qualified takeaways."""
    names = [n for n in ORDER if n in result['categories']]
    names += [n for n in result['categories'] if n not in names]
    categories = []
    opponent = 'the simulated AI' if simulated else 'the AI'
    for name in names:
        s = result['categories'][name]
        n = s['total']
        rows = [r for r in result['rows'] if r['category'] == name]
        human_kinds = [r['kind'] for r in rows if r['outcome'] == 'human_only']
        ai_kinds = [r['kind'] for r in rows if r['outcome'] == 'ai_only']
        wrong_kinds = [r['kind'] for r in rows if r['outcome'] == 'both_wrong']
        parts = []
        if human_kinds:
            parts.append('You alone answered correctly on ' + ', '.join(human_kinds) + '.')
        if ai_kinds:
            parts.append(f'Only {opponent} answered correctly on ' + ', '.join(ai_kinds) + '.')
        if s['both_correct']:
            parts.append(f'Both got {s["both_correct"]}/{n} correct.')
        if wrong_kinds:
            parts.append('Both missed ' + ', '.join(wrong_kinds) + '.')
        if s['different'] == 0:
            interpretation = 'No answer divergence was observed in this category.'
        elif s['human'] > s['ai']:
            interpretation = f'You had higher accuracy on these particular {name.lower()} questions.'
        elif s['human'] < s['ai']:
            interpretation = f'{opponent.capitalize()} had higher accuracy on these particular {name.lower()} questions.'
        else:
            interpretation = 'Equal accuracy, but different answers: scores alone conceal the mismatch.'
        if s['both_wrong_different']:
            interpretation += ' At least one disagreement occurred when neither answer was correct.'
        categories.append(dict(name=name, **s, disagreement_rate=100*s['different']/n,
                               focus=FOCUS.get(name, 'these reasoning tasks'),
                               evidence=' '.join(parts), interpretation=interpretation))

    max_rate = max((Fraction(c['different'], c['total']) for c in categories), default=Fraction(0))
    top = [c['name'] for c in categories if max_rate and Fraction(c['different'], c['total']) == max_rate]
    if not top:
        headline = 'No answer divergence in this game'
        headline_detail = 'Both players chose the same options throughout. That does not establish identical reasoning or correctness.'
    elif len(top) == 1:
        headline = 'Biggest mismatch: ' + top[0]
        headline_detail = f'Answers differed on {float(max_rate)*100:.0f}% of this category\'s questions.'
    else:
        headline = 'Joint biggest mismatch: ' + ', '.join(top)
        headline_detail = f'Each of these categories had {float(max_rate)*100:.0f}% disagreement. There is no unique largest mismatch.'

    totals = {k: sum(c[k] for c in categories) for k in ('both_correct', 'human_only', 'ai_only', 'both_wrong')}
    lessons = []
    if simulated:
        lessons.append('This is a demonstration of the analysis, not an experiment measuring AI. The AI answers were simulated; use live mode for a real comparison.')
    else:
        if totals['human_only'] and totals['ai_only']:
            lessons.append('Complementary successes: each player solved at least one question the other missed. On these questions, checking both answers can reveal useful alternatives, but a correct answer still needs verification.')
        elif totals['human_only']:
            lessons.append('You solved questions the AI missed in this round. Human review may catch model mistakes; this game does not establish a general human advantage.')
        elif totals['ai_only']:
            lessons.append('The AI solved questions you missed in this round. Its answers may help identify mistakes, but this game does not establish a general AI advantage.')
        else:
            lessons.append('Neither player answered any question correctly that the other missed. There was no observed complementary accuracy advantage in this round.')
        if totals['both_wrong']:
            lessons.append(f'Both missed {totals["both_wrong"]} question(s). Even agreement can be wrong; check answers against independent evidence or the answer key.')
        if totals['both_correct']:
            lessons.append(f'Both got {totals["both_correct"]} question(s) correct. Shared success shows agreement on those tasks, not that the underlying reasoning was identical.')
        if top:
            lessons.append('The largest disagreement is a candidate for further testing, not proof that either humans or AI are better at that skill.')
    limitations = ('Only six questions (two per category), one human and one AI are represented. '
                   'A single question changes a category rate by 50 percentage points. '
                   'The questions are multiple choice and not a validated intelligence test. '
                   'Visual tasks use text/symbol diagrams, not images; the results do not measure general visual perception. '
                   'Final answers alone cannot show why either player made a mistake or how they reasoned.')
    next_step = ('Repeat live games with more participants and models, use the same question sets for fair comparisons, '
                 'and report accuracy and disagreement by category alongside sample sizes. '
                 'Collect reasoning or response time separately if you want to test those explanations.')
    # A concise, evidence-first summary for the top of the results screen.
    # The AI returns answer choices only; never invent reasons for its errors.
    total = sum(c['total'] for c in categories)
    different = result['different']
    comparison = (f'You and {opponent} chose different answers on {different} of {total} '
                  f'questions ({result["mismatch"]:.0f}%).')
    category_lines = []
    for c in categories:
        rows = [r for r in result['rows'] if r['category'] == c['name']]
        details = []
        for outcome, prefix in [('human_only', 'Only you solved '),
                                ('ai_only', f'Only {opponent} solved ')]:
            kinds = [r['kind'] for r in rows if r['outcome'] == outcome]
            if kinds:
                details.append(prefix + ', '.join(kinds) + '.')
        missed = [r['kind'] for r in rows if r['outcome'] == 'both_wrong' and r['different']]
        if missed:
            details.append('Both chose different wrong answers on ' + ', '.join(missed) + '.')
        shared_wrong = [r['kind'] for r in rows if r['outcome'] == 'both_wrong' and not r['different']]
        if shared_wrong:
            details.append('Both chose the same wrong answer on ' + ', '.join(shared_wrong) + '.')
        if c['both_correct']:
            details.append(f'Both solved {c["both_correct"]}/{c["total"]} correctly.')
        category_lines.append(dict(name=c['name'], different=c['different'], total=c['total'],
                                   detail=' '.join(details)))
    if totals['human_only'] and totals['ai_only']:
        takeaway = 'Each found correct answers the other missed. Comparing both may reveal complementary strengths; verify which answer is right.'
    elif totals['human_only']:
        takeaway = f'Only you found correct answers that {opponent} missed in this round. Human review can help catch errors.'
    elif totals['ai_only']:
        takeaway = f'Only {opponent} found correct answers you missed in this round. Checking an AI answer may help identify errors.'
    elif different:
        takeaway = 'Different answers did not produce a unique correct answer for either player. Disagreement alone is not evidence of a strength.'
    else:
        takeaway = 'The answers matched, but agreement does not establish identical reasoning or a general similarity in abilities.'
    if totals['both_wrong']:
        takeaway += f' Both missed {totals["both_wrong"]}/{total}; independent verification matters.'
    if simulated:
        takeaway = ('Illustrative only: the responses were simulated, not measured AI performance. ' +
                    'In a live game, this pattern would prompt you to check the answer key and investigate the disagreements.')
    else:
        takeaway += ' Six questions suggest hypotheses, not general conclusions about humans or AI.'
    overview = dict(comparison=comparison, category_lines=category_lines, takeaway=takeaway)
    return dict(categories=categories, top_categories=top, headline=headline,
                headline_detail=headline_detail, lessons=lessons, totals=totals,
                limitations=limitations, next_step=next_step, overview=overview)
