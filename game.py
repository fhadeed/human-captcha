import json

# Curated OpenAI chat models with structured-output support.
# Account access and model availability may vary.
AI_MODELS = {
    'gpt-6-luna': 'GPT-6 Luna (efficient)',
    'gpt-6.1-terra': 'GPT-6.1 Terra',
    'gpt-6.2-sol': 'GPT-6.2 Sol',
    'gpt-6.2-astra': 'GPT-6.2 Astra',
    'gpt-5.4-mini': 'GPT-5.4 mini',
    'gpt-4.1-mini': 'GPT-4.1 mini (legacy)',
}
DEFAULT_MODEL = 'gpt-6-luna'
SIMULATED_OPPONENT = 'Simulated AI'


def opponent_label(model, demo=False):
    return SIMULATED_OPPONENT if demo else f'AI ({model})'


QUESTIONS = [
    dict(category='Computation', question='What is 37 × 46?', options=['1602','1702','1722','1802'], answer=1, explanation='37 × (40 + 6) = 1480 + 222 = 1702.'),
    dict(category='Computation', question='What is the remainder when 7 to the power of 11 is divided by 10?', options=['1','3','7','9'], answer=1, explanation='The last digits cycle 7, 9, 3, 1. The 11th is 3.'),
    dict(category='Context', question='You overtake the runner in second place. What position are you now in?', options=['First','Second','Third','Cannot tell'], answer=1, explanation='You take the position of the runner you overtook.'),
    dict(category='Context', question='A sign says “Do not feed the ducks bread.” Which action explicitly violates the sign?', options=['Eating bread nearby','Giving bread to a duck','Giving peas to a duck','Taking a photo of a duck'], answer=1, explanation='The prohibited action is feeding bread to ducks.'),
    dict(category='Spatial reasoning', question='Rotate this grid 90 degrees clockwise. Where does X end up?', diagram='X . .\n. . .\n. . .', options=['Top left','Bottom left','Top right','Bottom right'], answer=2, explanation='A clockwise rotation moves the top-left corner to the top-right.'),
    dict(category='Spatial reasoning', question='Starting at S, follow the moves right, down, down, left. Which letter do you reach?', diagram='S A B\nC D E\nF G H', options=['F','G','C','H'], answer=0, explanation='S → A → D → G → F.'),
]

def validate(answers):
    if not isinstance(answers,list) or len(answers)!=len(QUESTIONS) or any(type(x) is not int or not 0<=x<4 for x in answers):
        raise ValueError('Expected six integer choices between 0 and 3.')
    return answers

def compare(human, ai, questions=QUESTIONS):
    validate(human); validate(ai)
    result=dict(human=0,ai=0,different=0,categories={},rows=[])
    for q,h,a in zip(questions,human,ai):
        c=result['categories'].setdefault(q['category'],dict(human=0,ai=0,total=0,different=0,both_correct=0,human_only=0,ai_only=0,both_wrong=0,both_wrong_different=0))
        c['total']+=1
        for player,choice in [('human',h),('ai',a)]:
            correct=int(choice==q['answer']); result[player]+=correct; c[player]+=correct
        h_correct, a_correct = h == q['answer'], a == q['answer']
        outcome = ('both_correct' if h_correct and a_correct else
                   'human_only' if h_correct else 'ai_only' if a_correct else 'both_wrong')
        c[outcome] += 1
        c['different'] += int(h != a)
        c['both_wrong_different'] += int(outcome == 'both_wrong' and h != a)
        result['different']+=int(h!=a)
        result['rows'].append(dict(human=h,ai=a,different=h!=a,outcome=outcome,
                                   category=q['category'],kind=q.get('kind',q['question'])))
    result['mismatch']=100*result['different']/len(questions)
    return result

def get_ai_answers(client,model,questions=QUESTIONS):
    public=[{k:q[k] for k in ('question','options','diagram') if k in q} for q in questions]
    response=client.chat.completions.create(model=model,messages=[{'role':'system','content':'Answer each multiple choice question. Return only a JSON object with key answers containing six zero-based integer option indices, in order. Do not include explanations.'},{'role':'user','content':json.dumps(public)}],response_format={'type':'json_schema','json_schema':{'name':'captcha_answers','strict':True,'schema':{'type':'object','properties':{'answers':{'type':'array','items':{'type':'integer','enum':[0,1,2,3]}}},'required':['answers'],'additionalProperties':False}}})
    return validate(json.loads(response.choices[0].message.content)['answers'])



def run_opponent(questions, model=DEFAULT_MODEL, demo=False, client=None):
    """Return answers and the label of the opponent actually used."""
    if demo:
        answers = [q['answer'] if i not in (1, 2) else (q['answer'] + 1) % 4
                   for i, q in enumerate(questions)]
    else:
        if model not in AI_MODELS:
            raise ValueError('Choose a supported model from the dropdown.')
        if client is None:
            raise ValueError('A live AI opponent requires an API client.')
        answers = get_ai_answers(client, model, questions)
    return answers, opponent_label(model, demo)
