import os
from html import escape
from pathlib import Path

import streamlit as st
from openai import OpenAI
from game import (compare, run_opponent, opponent_label, AI_MODELS,
                  DEFAULT_MODEL, SIMULATED_OPPONENT)
from generator import CHALLENGE_TYPES, generate_questions
from diagrams import diagram_markup
from insights import summarize
from visuals import render_visualizations

st.set_page_config(page_title='Human CAPTCHA | Out of Sync', page_icon='🧠', layout='centered')
ss = st.session_state
st.markdown('<style>' + Path(__file__).with_name('style.css').read_text(encoding='utf-8') + '</style>', unsafe_allow_html=True)


def markup(html):
    st.markdown(html, unsafe_allow_html=True)


def text(value):
    return escape(str(value))


def compact_header(label):
    markup(f'<div class="arc-compact"><div class="arc-logo">HUMAN<span> CAPTCHA</span></div>'
           f'<span class="arc-chip">{text(label)}</span></div>')


def start_game():
    history = set(ss.get('seen_kinds', []))
    ss.questions = generate_questions(ss.get('questions'), history)
    ss.seen_kinds = list(history)
    ss.answers = []
    ss.game_id = ss.get('game_id', 0) + 1
    ss.phase = 'play'
    ss.pop('result', None)
    ss.pop('opponent', None)


def reset_game():
    ss.phase = 'start'
    ss.answers = []
    ss.pop('result', None)
    ss.pop('opponent', None)
    # Keep question rotation history and game ID for the current session.


def submit_answer(game_id, index, choice):
    if ss.phase != 'play' or game_id != ss.game_id or index != len(ss.answers):
        return
    if type(choice) is not int or not 0 <= choice < len(ss.questions[index]['options']):
        return
    ss.answers.append(choice)
    if len(ss.answers) == len(ss.questions):
        ss.phase = 'compare'


def progress_track(total, current=True):
    # Only completion is shown. No answer checking occurs here.
    count = len(ss.answers)
    statuses = ['locked'] * count
    if current and count < total:
        statuses.append('current')
    statuses += ['pending'] * (total - len(statuses))
    markup('<div class="arc-track" aria-label="Question progress">' + ''.join(
        f'<div class="arc-step {status}" title="Question {i+1}: {"saved" if status == "locked" else status}"></div>'
        for i, status in enumerate(statuses)) + '</div>')
    st.caption(f'{count}/{total} answers saved · Results revealed after the last question')


def render_results(r, label):
    simulated = label == SIMULATED_OPPONENT
    summary = summarize(r, simulated=simulated)
    overview = summary['overview']
    if simulated:
        st.warning('Offline demonstration: these are simulated responses, not measured AI performance.')
    st.subheader('Round summary — where you and AI diverged')
    markup(f'<div class="arc-summary"><div class="arc-kicker">DIVERGENCE REPORT / {text(label)}</div>'
           f'<div class="arc-summary-title">{text(summary["headline"])}</div>'
           f'<p>{text(overview["comparison"])} {text(summary["headline_detail"])}</p>' +
           ''.join(f'<div class="arc-summary-row"><strong>{text(c["name"])}</strong>'
                   f'<span class="arc-summary-count">{c["different"]}/{c["total"]} different</span>'
                   f'<p>{text(c["detail"])}</p></div>' for c in overview['category_lines']) +
           f'<div class="arc-summary-lesson"><strong>What this round suggests</strong>'
           f'<p>{text(overview["takeaway"])}</p></div></div>')
    st.caption('The summary describes observed answers, not private reasoning or general intelligence.')
    st.subheader('Explore the mismatch')
    for chart in render_visualizations(r, ss.questions):
        st.html(chart)
    if simulated:
        st.caption('All visualizations above describe simulated AI answers only.')
    st.subheader('What did we learn?')
    for lesson in summary['lessons']:
        st.markdown('- ' + lesson)
    st.caption(summary['limitations'])
    st.caption('The human questions are untimed, and correctness is withheld until the end. The AI receives the same questions and answer options, without the human answers or answer key.')
    with st.expander('How to make this a stronger experiment'):
        st.write(summary['next_step'])
    with st.expander('Accuracy and category evidence'):
        n = len(ss.questions)
        st.caption(f'Human accuracy: {r["human"]}/{n} · AI accuracy: {r["ai"]}/{n}. Accuracy and answer disagreement are separate measures.')
        for c in summary['categories']:
            st.markdown(f'**{c["name"]}**')
            st.caption(f'Human: {c["human"]}/{c["total"]} correct · AI: {c["ai"]}/{c["total"]} correct · {c["different"]}/{c["total"]} different answers')
            st.write(c['evidence'])
            st.write(c['interpretation'])
    st.subheader('Answer breakdown')
    for i, row in enumerate(r['rows']):
        q = ss.questions[i]
        with st.expander(f'{"↔ Different" if row["different"] else "= Matched"} / Q{i+1}: {q["kind"]}'):
            st.write(q['question'])
            if q.get('diagram'):
                st.html(diagram_markup(q['diagram']))
            st.write(f'You: {q["options"][row["human"]]}')
            st.write(f'AI: {q["options"][row["ai"]]}')
            st.write(f'Correct: {q["options"][q["answer"]]}')
            st.caption(q['explanation'])
    st.button('↻ Play again — new challenges', type='primary', use_container_width=True, on_click=reset_game)


if 'phase' not in ss:
    reset_game()

with st.sidebar:
    st.header('AI settings')
    key = st.text_input('OpenAI API key', type='password', value=os.getenv('OPENAI_API_KEY',''))
    demo = st.checkbox('Offline demo (simulated AI)', value=not bool(key))
    model = st.selectbox('AI model', options=list(AI_MODELS), index=list(AI_MODELS).index(DEFAULT_MODEL),
                         format_func=AI_MODELS.__getitem__, key='selected_ai_model', disabled=demo,
                         help='Choose the model that answers your six questions in live mode.')
    if demo:
        st.caption('Simulated answers, not the selected model.')
    else:
        st.caption(f'API model: {model}. Access depends on your API account.')
    st.divider()
    st.caption('Live mode sends only the questions and choices, not your answers or the answer key.')
    st.button('↻ Restart', use_container_width=True, on_click=reset_game)

if ss.phase == 'start':
    markup('<div class="arc-hero"><div class="arc-kicker">OUT OF SYNC / INTERACTIVE EXPERIMENT</div>'
           '<h1 class="arc-title">HUMAN<br><span>CAPTCHA</span></h1>'
           '<p class="arc-sub">Same questions. Different minds. Explore where human and AI answers agree, diverge and complement one another.</p></div>')
    markup('<div class="experiment-domains">'
           '<div><span class="domain-icon">◫</span><b>Visual &amp; attention</b><small>Patterns, space and precision</small></div>'
           '<div><span class="domain-icon">∑</span><b>Logic &amp; numbers</b><small>Calculation and deduction</small></div>'
           '<div><span class="domain-icon">Aa</span><b>Language &amp; context</b><small>Meaning and interpretation</small></div></div>')
    st.write('Answer six questions at your own pace, two from each category. Then compare your answers with AI and explore the divergence report. There are no timers or competitive rewards.')
    st.info(f'Selected AI: {opponent_label(model, demo)}' + (' · demonstration only' if demo else ' · live API'))
    st.button('▶ Enter the challenge', type='primary', use_container_width=True, on_click=start_game)
    st.caption(f'No login · no database · {CHALLENGE_TYPES} challenge types · six questions per run')
elif ss.phase == 'play':
    i = len(ss.answers)
    q = ss.questions[i]
    compact_header(f'QUESTION {i+1:02d} / {len(ss.questions):02d}')
    progress_track(len(ss.questions))
    if i:
        markup(f'<div class="arc-feedback locked">QUESTION {i} · ANSWER SAVED</div>')
    markup(f'<div class="arc-question"><div class="arc-kicker">{text(q["category"])} / {text(q["kind"])}</div>'
           f'<p>{text(q["question"])}</p></div>')
    if q.get('diagram'):
        st.html(diagram_markup(q['diagram']))
    for j, option in enumerate(q['options']):
        st.button(f'{chr(65+j)}  ·  {option}', key=f'g{ss.game_id}_q{i}_{j}', use_container_width=True,
                  on_click=submit_answer, args=(ss.game_id, i, j))
    st.caption('Choose an answer to save it. Correctness and the AI comparison are revealed at the end.')
elif ss.phase == 'compare':
    compact_header('ANSWERS SAVED / READY TO COMPARE')
    progress_track(len(ss.questions), current=False)
    markup('<div class="arc-summary"><div class="arc-kicker">YOUR RESPONSES ARE COMPLETE</div>'
           '<div class="arc-summary-title">Where are our answers out of sync?</div>'
           '<p>Compare the same six challenges with AI to uncover shared answers, disagreements and complementary successes.</p></div>')
    st.write(f'AI for this comparison: **{opponent_label(model, demo)}**')
    if not demo and not key:
        st.error('Enter an API key or enable offline demo in the sidebar.')
    if st.button('⚡ Reveal the mismatch', type='primary', use_container_width=True, disabled=not demo and not key):
        try:
            with st.spinner('Comparing answers and finding mismatches…'):
                client = None if demo else OpenAI(api_key=key, timeout=60, max_retries=0)
                ai, label = run_opponent(ss.questions, model, demo, client)
            ss.result = compare(ss.answers, ai, ss.questions)
            ss.opponent = label
            ss.phase = 'results'
            st.rerun()
        except Exception as e:
            st.error(f'AI request failed ({type(e).__name__}). Check your key, select another available model or enable offline demo. Your answers are saved.')
else:
    compact_header('EXPERIMENT REPORT')
    render_results(ss.result, ss.opponent)
