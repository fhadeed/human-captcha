"""Six varied challenges per game, with session-level rotation and no extra API calls."""
import random

GROUPS = ('Logic & numbers', 'Language & context', 'Visual & attention')
TYPES_PER_CATEGORY = 28
CHALLENGE_TYPES = len(GROUPS) * TYPES_PER_CATEGORY
ROTATION_GAMES = TYPES_PER_CATEGORY // 2


def build_bank(rng=None):
    """84 distinct challenge structures; some also generate fresh values."""
    rng = rng or random
    bank = []

    def add(group, kind, prompt, correct, wrong, explanation, diagram=None):
        options = [str(correct)] + list(map(str, wrong))
        assert len(options) == len(set(options)) == 4, kind
        rng.shuffle(options)
        q = dict(category=GROUPS[group], kind=kind, question=prompt,
                 options=options, answer=options.index(str(correct)), explanation=explanation)
        if diagram is not None:
            q['diagram'] = diagram
        bank.append(q)

    # Logic & numbers: each entry has a different reasoning mechanism.
    a, b = rng.sample(range(23, 89), 2)
    v = a*b
    add(0, 'Mental arithmetic', f'Without a calculator, what is {a} x {b}?', v,
        [v+a, v-b, v+10], f'{a} multiplied by {b} is {v}.')
    start, step, inc = rng.randint(2, 15), rng.randint(3, 10), rng.randint(2, 5)
    seq = [start]
    for i in range(4):
        seq.append(seq[-1]+step+i*inc)
    v = seq[-1]+step+4*inc
    add(0, 'Number pattern', 'The gaps increase by a constant amount. What comes next? '+', '.join(map(str, seq))+' ...',
        v, [v-inc, v+inc, v+step+4*inc], f'The gaps grow by {inc}; the next gap is {step+4*inc}.')
    add(0, 'Probability', 'A bag contains 3 red and 2 blue balls. You draw two without replacement. What is the probability both are red?',
        '3/10', ['9/25', '1/2', '2/5'], '3/5 times 2/4 equals 3/10.')
    add(0, 'Deduction', 'Exactly one of Ava, Ben and Cleo broke a vase. Ava says "Ben did it". Ben says "I did not do it". Cleo says "Ava did not do it". Exactly one statement is true. Who broke it?',
        'Ava', ['Ben', 'Cleo', 'Impossible to determine'], 'If Ava did it, only Ben speaks the truth. Either other culprit would make two statements true.')
    add(0, 'Rate puzzle', 'Five identical printers make five posters in five minutes. How long do 100 such printers take to make 100 posters?',
        '5 minutes', ['20 minutes', '100 minutes', '500 minutes'], 'Each printer makes one poster in five minutes; all printers work in parallel.')
    add(0, 'Set logic', 'Every dax is a wug. No wug is a mip. Which statement must follow?',
        'No dax is a mip', ['Every wug is a dax', 'Some dax are mips', 'Every mip is a dax'], 'Daxes are contained within wugs, which have no overlap with mips.')
    add(0, 'Counterintuitive percentages', 'A jacket costs £100. Its price increases by 20%, then decreases by 20% of the new price. What is its final price?',
        '£96', ['£100', '£80', '£104'], '£100 becomes £120, then falls by £24 to £96.')
    add(0, 'Clock arithmetic', 'A clock shows 11:50 a.m. What time will it show 145 minutes later?',
        '2:15 p.m.', ['1:35 p.m.', '2:05 p.m.', '2:25 p.m.'], '145 minutes is 2 hours and 25 minutes.')
    add(0, 'Modular arithmetic', 'What is the last digit of 7 raised to the power of 23?',
        '3', ['1', '7', '9'], 'The cycle is 7, 9, 3, 1. The exponent 23 leaves remainder 3 when divided by 4.')
    add(0, 'Constraint scheduling', 'Four talks A, B, C and D are each given once. B is before A, D immediately follows A, and C is before B. Which order is possible?',
        'C B A D', ['B C A D', 'C B D A', 'B A D C'], 'C must precede B, which precedes A, with D directly after A.')
    add(0, 'Counting combinations', 'You have 4 shirts and 3 pairs of trousers. You can wear any combination except the red shirt with the black trousers. How many outfits are allowed?',
        '11', ['7', '12', '10'], 'There are 4 x 3 = 12 combinations, minus the one forbidden pair.')
    add(0, 'Estimation', 'Which is closest to the number of minutes in a non-leap year?',
        '500,000', ['50,000', '5,000,000', '100,000'], '365 x 24 x 60 = 525,600 minutes.')
    add(0, 'Binary decoding', 'Read 10110 as a base-two number, with place values 16, 8, 4, 2, 1. What is it in base ten?',
        '22', ['20', '24', '26'], '16 + 4 + 2 = 22.')
    add(0, 'Invariant', 'A drawer contains socks in just three colours, with at least four socks of each colour. In the dark, how many must you take to guarantee a matching-colour pair?',
        '4', ['2', '3', '5'], 'At worst, the first three socks are all different colours. The fourth must match one.')

    # Language & context: distinct linguistic and everyday reasoning skills.
    add(1, 'Sarcasm', 'After a laptop crashes just before a deadline, Jo says, "Perfect timing." What is Jo most likely communicating?',
        'Frustration at the timing', ['Approval of the timing', 'A request to set a clock', 'That the deadline changed'], 'The negative situation conflicts with the literal praise, signalling sarcasm.')
    add(1, 'Reference resolution', 'The trophy would not fit in the suitcase because it was too small. Which object was too small?',
        'The suitcase', ['The trophy', 'Both objects', 'Neither object'], 'The suitcase is too small to contain the trophy; a smaller trophy would fit more easily.')
    add(1, 'Ambiguity', 'A message reads "Meet me next Friday." You do not know whether the sender means the upcoming Friday or the one after. What is the most reliable response?',
        'Ask for the calendar date', ['Assume the upcoming Friday', 'Assume the later Friday', 'Pick whichever is convenient'], 'A specific date resolves the ambiguity instead of guessing.')
    add(1, 'Physical common sense', 'A sealed empty plastic bottle floats in water. You push it underwater, release it, and it remains sealed. What will it do?',
        'Rise to the surface', ['Sink to the bottom', 'Stay at the release depth', 'Dissolve immediately'], 'The sealed bottle has positive buoyancy and rises when released.')
    add(1, 'Social etiquette', 'A colleague privately tells you they are not ready to share their personal news. A teammate asks you about it. What best respects the colleague’s request?',
        'Say you cannot share their private news', ['Tell the teammate everything', 'Post a hint in the team chat', 'Invent a different story about them'], 'Respect the expressed boundary rather than disclosing or inventing information.')
    add(1, 'Hidden assumption', 'Someone says "Every person I asked likes the new menu, so everyone in the city must like it." Which is the clearest flaw?',
        'The people asked may not represent the city', ['Menus cannot be liked', 'Cities have only one resident', 'Everyone must dislike the menu'], 'A possibly unrepresentative sample cannot establish a universal claim.')
    add(1, 'Literal instruction', 'A sign says "No bicycles inside the library." Which action clearly breaks the stated rule?',
        'Wheeling a bicycle through the library entrance', ['Reading about bicycles inside', 'Parking a bicycle outside', 'Carrying a bicycle helmet inside'], 'The explicit prohibition is on bicycles inside the library.')
    add(1, 'Temporal inference', 'You receive a message: "I had already eaten when Sam arrived." Which event happened first?',
        'The speaker ate', ['Sam arrived', 'Both happened at the same instant', 'The message was sent'], 'The past perfect places the eating before the arrival.')
    add(1, 'Word meaning', 'In the sentence "The team will table the proposal until Monday," where table means postpone, what will happen to the proposal?',
        'It will be considered later', ['It will be put on a physical table', 'It will immediately become law', 'It will be permanently deleted'], 'In the specified sense, to table something is to defer consideration.')
    add(1, 'Counterfactual', 'If the train had arrived on time, Lee would have caught the connection. The train arrived late. What can you conclude with certainty from these statements alone?',
        'The train was late', ['Lee definitely missed the connection', 'Lee definitely caught the connection', 'The connecting train was cancelled'], 'The conditional does not say what happened when its condition was false.')
    add(1, 'Anagram', 'Which word uses exactly the same letters as LISTEN, including their counts?',
        'SILENT', ['LITTLE', 'SILVER', 'LISTED'], 'Both LISTEN and SILENT contain exactly E, I, L, N, S, T.')
    add(1, 'Causal reasoning', 'Ice cream sales and swimming both rise on hot days. Which explanation best accounts for both increases without assuming that buying ice cream causes swimming?',
        'Hot weather encourages both activities', ['Swimming always requires ice cream', 'Ice cream changes the weather', 'The two increases prove direct causation'], 'A shared cause, hot weather, can explain both increases.')
    add(1, 'Perspective taking', 'Nina puts a key in a blue box and leaves. While she is away, Omar moves it to a red box. Nina did not see the move or hear about it. Where will Nina expect the key to be?',
        'The blue box', ['The red box', 'Both boxes', 'Outside the room'], 'Nina has not learned that the key was moved, so her belief is based on the original location.')
    add(1, 'Instruction priority', 'A recipe says bake for 20 minutes, but also says "Remove immediately if the top starts burning." At minute 12 the top starts burning. What should you do according to the recipe?',
        'Remove it now', ['Wait until minute 20', 'Add another 20 minutes', 'Turn the oven hotter'], 'The specific emergency condition overrides the usual baking time.')

    # Visual & attention: same monospaced stimulus is sent to the live opponent.
    n = rng.choice([3, 4, 5]); r, c = rng.choice([(0,0),(0,n-1),(n-1,0),(n-1,n-1)])
    turns = rng.choice([1,2,3]); rr, cc = r, c
    for _ in range(turns): rr, cc = cc, n-1-rr
    corners = {(0,0):'Top left',(0,n-1):'Top right',(n-1,0):'Bottom left',(n-1,n-1):'Bottom right'}
    correct = corners[rr,cc]
    add(2, 'Mental rotation', f'Rotate the grid {turns*90} degrees clockwise. Where does X end up?', correct,
        [x for x in corners.values() if x != correct], f'After rotation, X is at the {correct.lower()}.',
        '\n'.join(' '.join('X' if (i,j)==(r,c) else '.' for j in range(n)) for i in range(n)))
    add(2, 'Exact symbol count', 'How many uppercase A characters appear in the grid? Count only the grid.',
        '7', ['6','8','9'], 'The rows contain 2, 1, 3 and 1 A characters.', 'A 4 A H\n4 H A 4\nA A H A\nH 4 4 A')
    add(2, 'Mirror reflection', 'Reflect the grid left-to-right (across its vertical centre line). Which letter will be in the top-left cell?',
        'C', ['A','D','F'], 'The top-right cell moves to the top-left.', 'A B C\nD E F\nG H I')
    add(2, 'Visual search', 'Which row contains the exact consecutive sequence B8B (uppercase B, digit 8, uppercase B)?',
        'Row 3', ['Row 1','Row 2','Row 4'], 'Only row 3 contains B8B.', '1: B88BB8\n2: 8BB88B\n3: 88B8B8\n4: BB88BB')
    add(2, 'Path tracing', 'Start at S and move right, down, down, left. What letter do you reach?',
        'F', ['G','C','H'], 'S to A to D to G to F.', 'S A B\nC D E\nF G H')
    add(2, 'Map orientation', 'You face north. Turn right, then turn 180 degrees, then turn left. Which way do you face?',
        'South', ['North','East','West'], 'North to east, east to west, west to south.')
    add(2, 'Spatial adjacency', 'Which of the listed letters shares an edge with X but not with O? Diagonals do not count.',
        'B', ['F','A','C'], 'B is directly above X, but not next to O.', 'A B C\nD X E\nF O G')
    add(2, 'Spot the change', 'Exactly one character changed between these codes. At which position, counting from 1, did the change occur?',
        '7', ['5','6','8'], 'Character 7 changed from B to 8.', 'Original: 7Q0L2MBZ4\nChanged:  7Q0L2M8Z4')
    add(2, 'Shape symmetry', 'Which of these uppercase block-letter patterns has horizontal reflection symmetry (top and bottom match)?',
        'Pattern C', ['Pattern A','Pattern B','Pattern D'], 'Pattern C has identical first and last rows.', 'A     B     C     D\n###   #..   ###   ..#\n#..   ###   ..#   .##\n#..   ..#   ###   ###')
    add(2, 'Coordinate lookup', 'Rows are numbered 1 to 4 from top to bottom and columns 1 to 4 from left to right. What is at row 3, column 2?',
        'K', ['J','L','N'], 'The third row is J K L M, so its second entry is K.', 'Q R S T\nA B C D\nJ K L M\nN O P U')
    add(2, 'Intersection', 'Imagine placing grid A directly over grid B. How many cells contain X in both grids?',
        '2', ['1','3','4'], 'The shared X cells are row 1 column 1 and row 3 column 2.', 'Grid A    Grid B\nX . X     X X .\n. X .     X . .\n. X .     . X X')
    add(2, 'Sequence reversal', 'Reverse the order of the characters in this code. Which option is exactly correct?',
        '9kB2q7', ['9KB2q7','9kBq27','7q2Bk9'], 'Reading 7q2Bk9 from right to left gives 9kB2q7.', '7q2Bk9')
    add(2, 'Grid connectivity', 'How many separate groups of X are there? Cells connect only when they share an edge, not a corner.',
        '3', ['2','4','5'], 'The top-left cluster, the top-right isolated X and the bottom-right cluster are separate.', 'X X . X\nX . . .\n. . X X\n. . . X')
    add(2, 'Reading precision', 'Which option is exactly the same as the reference, including capitalization and punctuation?',
        'mQ-8_bL', ['mQ_8-bL','mQ-8_bl','mO-8_bL'], 'The reference contains uppercase Q and L, a hyphen before 8 and an underscore after it.', 'mQ-8_bL')
    # More logic & numbers: probability, constraints, and non-obvious deductions.
    add(0, 'Base-rate reasoning', 'Of 1000 devices, 10 are defective. A scanner flags all 10 defective devices and 90 working devices. If a device is flagged, what fraction of flagged devices is defective?',
        '1/10', ['1/100', '9/10', '1/2'], 'There are 100 flagged devices, of which 10 are defective.')
    add(0, 'Weighted average', 'A runner covers the first 6 km at 12 km/h and the next 6 km at 6 km/h. What is the average speed over the entire journey?',
        '8 km/h', ['9 km/h', '10 km/h', '7 km/h'], 'The two legs take half an hour and one hour. Total distance 12 km divided by 1.5 hours is 8 km/h.')
    add(0, 'Exponential growth', 'A patch of algae doubles in area every day. It covers the whole pond on day 30. On which day did it cover exactly one quarter of the pond?',
        'Day 28', ['Day 7.5', 'Day 15', 'Day 29'], 'One day before full coverage it covered half; two days before it covered one quarter.')
    add(0, 'Conditional probability', 'Two fair coins are tossed. You are told that at least one shows heads. What is the probability that both show heads?',
        '1/3', ['1/2', '1/4', '2/3'], 'The equally likely remaining ordered outcomes are HH, HT and TH; only HH has two heads.')
    add(0, 'Necessary condition', 'A machine starts only if its safety switch is on. The safety switch is on. What must be true?',
        'The machine may or may not start', ['The machine must start', 'The machine cannot start', 'The switch must be faulty'], 'The switch being on is necessary, not sufficient; other conditions may be required.')
    add(0, 'Parity', 'A lamp starts off. Pressing any one of its buttons toggles it between on and off. After 37 button presses, what is its state?',
        'On', ['Off', 'Depends on which button', 'Impossible to determine'], 'Every pair of presses restores the starting state; 37 is odd, leaving one toggle.')
    add(0, 'Optimization', 'You need exactly 18 tickets. Tickets are sold for £4 each or in packs of 5 for £17. What is the cheapest way to buy exactly 18 tickets?',
        '£63', ['£72', '£68', '£64'], 'Three packs give 15 tickets for £51, plus three singles for £12. Each pack saves £3 compared with singles.')
    add(0, 'Reverse average', 'The average age of four people is 30. A fifth person joins and the average increases to 32. How old is the fifth person?',
        '40', ['32', '34', '38'], 'The original total is 120; the new total is 160. The difference is 40.')
    add(0, 'Ordering constraints', 'Mia is taller than Ravi. Zoe is shorter than Ravi but taller than Leo. Which statement must be true?',
        'Mia is taller than Zoe', ['Leo is taller than Ravi', 'Zoe is taller than Mia', 'Ravi is shorter than Leo'], 'The order from tallest to shortest is Mia, Ravi, Zoe, Leo.')
    add(0, 'Exchange puzzle', 'You exchange 3 empty bottles for 1 full bottle. You start with 8 full bottles and drink them. You can keep exchanging empties and drinking, but cannot borrow bottles. How many bottles can you drink in total?',
        '11', ['10', '12', '13'], 'Drink 8, exchange 6 empties for 2 more and drink them. Four empties remain. Exchange 3 for 1 more, leaving 2 empties after drinking it.')
    add(0, 'Overlap counting', 'In a group of 40 people, 26 like tea, 21 like coffee, and 5 like neither. How many like both tea and coffee?',
        '12', ['7', '17', '5'], '35 like at least one. Inclusion-exclusion gives 26 + 21 - 35 = 12.')
    add(0, 'Unit price comparison', 'A shop has two boxes of the same product: 750 g for £3.60 and 500 g for £2.50. Which is cheaper per kilogram?',
        '750 g box', ['500 g box', 'Both cost the same per kilogram', 'Cannot tell without the number of items'], 'The larger box costs £4.80/kg; the smaller one costs £5/kg.')
    x = rng.randint(12, 27)
    y = rng.randint(3, 7)
    total = x * 2 + y
    add(0, 'Reverse algebra', f'Two identical notebooks and a pen cost £{total}. The pen costs £{y}. How much does one notebook cost?',
        f'£{x}', [f'£{x+y}', f'£{x-1}', f'£{2*x}'], f'Subtract the pen price: {total} - {y} = {2*x}. Divide by two to get £{x}.')
    add(0, 'Expected value', 'A game pays £12 if a fair six-sided die lands on 6, and nothing otherwise. It costs £3 to play. What is the expected net gain or loss per play?',
        'Lose £1', ['Gain £2', 'Gain £9', 'Break even'], 'The expected payout is £12/6 = £2. Subtract the £3 entry cost to obtain -£1.')

    # More language & context: pragmatics, scope, evidence, and perspective.
    add(1, 'Indirect request', 'At dinner, someone looks at the salt beside you and says, "Can you reach the salt?" What are they most likely asking you to do?',
        'Pass them the salt', ['Describe your arm length', 'Check the salt ingredients', 'Confirm whether salt exists'], 'The context makes this a polite indirect request rather than a literal question about ability.')
    add(1, 'Quantifier scope', 'The notice says "Not all applicants need an interview." Which statement has the same meaning?',
        'At least one applicant does not need an interview', ['No applicants need interviews', 'All applicants need interviews', 'Exactly one applicant needs an interview'], 'Negating "all" means at least one exception; it does not establish how many need interviews.')
    add(1, 'Presupposition', 'Someone asks, "When did you stop working nights?" What does the question take for granted?',
        'You previously worked nights', ['You currently work nights', 'You were fired', 'You never worked nights'], 'The question presupposes a past period of working nights and its ending.')
    add(1, 'Ambiguous attachment', '"I saw the person with binoculars." What can be determined from this sentence alone?',
        'Either the observer or the person could have had the binoculars', ['Only the observer had binoculars', 'Only the person had binoculars', 'Both had binoculars'], 'The phrase "with binoculars" could describe the means of seeing or the person being seen.')
    add(1, 'Conditional permission', 'A sign reads: "Visitors may enter the garden unless a red flag is flying." A red flag is flying. What follows from the sign?',
        'The sign does not grant permission to enter now', ['Visitors are explicitly invited to enter', 'Visitors must enter immediately', 'The flag is certainly decorative'], 'The red flag is the exception to the permission. The sign does not establish any other source of permission.')
    add(1, 'Evidence versus claim', 'A review says a battery lasted ten hours in one test. The advert claims it always lasts at least ten hours. What does the review establish?',
        'It lasted ten hours in that test', ['It always lasts at least ten hours', 'It never lasts more than ten hours', 'Every other review is wrong'], 'A single observation does not establish performance under all conditions.')
    add(1, 'Temporal perspective', 'On Tuesday, Alex writes a note saying, "I will send the package the day after tomorrow." You first read the note on Friday. On which day did Alex intend to send the package?',
        'Thursday', ['Saturday', 'Sunday', 'Friday'], 'The time reference is the day Alex wrote the note, Tuesday, not the day you read it.')
    add(1, 'Idiomatic interpretation', 'During a difficult meeting, a manager says, "Let us not move the goalposts halfway through." What do they most likely mean?',
        'Do not change the success criteria during the task', ['Move the meeting outdoors', 'Stop discussing the deadline entirely', 'Change the location of the project'], 'Moving the goalposts is an idiom for changing the criteria after a process has begun.')
    add(1, 'Speaker commitment', 'Sam says, "I suspect the file is on the server, but I have not checked." Which description is most accurate?',
        'Sam has an unverified belief about the file', ['Sam has confirmed the file exists', 'Sam knows the file is missing', 'Sam is promising to delete the file'], 'The words "suspect" and "have not checked" explicitly indicate uncertainty.')
    add(1, 'Exception handling', 'A room is reserved for staff, except that visitors with a staff escort may enter. A visitor arrives with a staff escort. What does this rule allow?',
        'The visitor may enter', ['The visitor is forbidden to enter', 'Only the escort may enter', 'Every visitor may enter without an escort'], 'The visitor satisfies the explicitly stated exception.')
    add(1, 'Source attribution', 'Priya tells Dan that Mei said the lift was broken. Dan then tells you, "Priya saw the lift break." What has Dan added that is not established by Priya’s original statement?',
        'That Priya witnessed the lift breaking', ['That Mei reported a broken lift', 'That Priya spoke to Dan', 'That the report concerned a lift'], 'Priya reported Mei’s claim. The original statement does not establish that Priya witnessed the event herself.')
    add(1, 'Negation precision', '"The report does not say that the treatment failed." What does this sentence establish about whether the treatment worked?',
        'Neither success nor failure is established', ['It definitely worked', 'It definitely failed', 'The report explicitly says it worked'], 'Not asserting failure is not the same as asserting success.')
    add(1, 'Counterexample', 'Which observation disproves the claim "All wooden objects float in water"?',
        'One wooden object sinks', ['One metal object sinks', 'One wooden object floats', 'Two plastic objects float'], 'A single wooden object that does not float contradicts the universal statement.')
    add(1, 'Conflicting instructions', 'A colleague says "Please send the draft today, but wait for my approval before sending it to the client." No approval has arrived. Who can you send the draft to without violating the stated restriction?',
        'The colleague who requested it', ['The client', 'Every external recipient', 'Nobody, including the colleague'], 'The restriction is on sending to the client; sending the draft to the requesting colleague is consistent with both instructions.')

    # More visual & attention: actual compact symbolic stimuli, not just wording.
    add(2, 'Diagonal search', 'Read the main diagonal from the top-left cell to the bottom-right cell. What code does it form?',
        'Q7MX', ['Q4TX','Q7NX','X M 7 Q'], 'The main diagonal uses row/column pairs (1,1), (2,2), (3,3), (4,4).', 'Q A 4 R\nB 7 K T\nP N M 6\nH 2 Z X')
    add(2, 'Transposition', 'Transpose the grid by swapping its rows and columns. Which letter will be in row 1, column 3 of the new grid?',
        'G', ['C','F','I'], 'The new (1,3) cell is the original (3,1) cell.', 'A B C\nD E F\nG H I')
    add(2, 'Local pattern matching', 'Which labelled 2-by-2 tile appears exactly in the grid, without rotating or reflecting it?',
        'Tile B', ['Tile A','Tile C','Tile D'], 'Tile B appears in rows 2–3 and columns 2–3: X O / O X.', 'GRID       A    B    C    D\nO O O      X X  X O  O X  X X\nO X O      X X  O X  X O  O O\nO O X')
    add(2, 'Row-column comparison', 'Which row has the same sequence as column 2, read from top to bottom?',
        'Row 3', ['Row 1','Row 2','Row 4'], 'Column 2 reads C A A D, exactly matching row 3.', '1: A C D B\n2: D A C B\n3: C A A D\n4: B D A C')
    add(2, 'Enclosed regions', 'Each # is a wall, and each dot is an open cell. From outside the grid you can enter any open edge cell and move through edge-sharing open cells only. How many open cells cannot be reached?',
        '3', ['2','4','5'], 'The three enclosed dots in row 3 cannot connect to an edge; the other dots can.', '..#####\n..#####\n###...#\n#######\n...####')
    add(2, 'Counting rectangles', 'How many axis-aligned rectangles of any size, including squares, are formed by the grid lines?',
        '18', ['6','12','24'], 'Choose any two of four vertical lines and any two of three horizontal lines: 6 × 3 = 18.', '+--+--+--+\n|  |  |  |\n+--+--+--+\n|  |  |  |\n+--+--+--+')
    add(2, 'Orientation discrimination', 'Which labelled arrow sequence is the result of rotating every arrow in the reference 90 degrees clockwise, without changing their order?',
        'Sequence C', ['Sequence A','Sequence B','Sequence D'], 'Up becomes right, left becomes up, down becomes left, and right becomes down.', 'Reference: ↑ ← ↓ →\nA:         ← ↓ → ↑\nB:         → ↓ ← ↑\nC:         → ↑ ← ↓\nD:         ↓ → ↑ ←')
    add(2, 'Nested bracket matching', 'Which numbered closing bracket matches the opening square bracket marked with ^?',
        '3', ['1','2','4'], 'The first two closers end the inner round and curly brackets. The third closes the marked square bracket.', '[ { ( ) } ] ( )\n^     1 2 3   4')
    add(2, 'Relative positioning', 'Which letter is exactly two columns to the left of P and one row below P?',
        'G', ['F','H','C'], 'P is at row 2, column 4. Row 3, column 2 is G.', 'A B C D\nE J K P\nF G H I\nL M N O')
    add(2, 'Overlapping sequences', 'How many times does ABA appear as a consecutive sequence in the reference? Overlapping matches count.',
        '3', ['1','2','4'], 'ABA starts at positions 1, 3 and 6.', 'ABABAABA')
    add(2, 'Column totals', 'Which column contains exactly three stars? Columns are numbered from left to right.',
        'Column 3', ['Column 1','Column 2','Column 4'], 'The four column totals are 2, 1, 3 and 4.', '* . * *\n. * * *\n* . . *\n. . * *')
    chars = rng.sample(list('ABCDEFGHJKLMNPQRSTUVWXYZ'), 8)
    source = ''.join(chars)
    selected = ''.join(chars[1::2])
    add(2, 'Alternating extraction', 'Read only the characters at even-numbered positions (2, 4, 6, 8), in their original order. Which code do you get?',
        selected, [''.join(chars[::2]), selected[::-1], ''.join(chars[2:6])],
        f'The even-numbered characters are {selected}, in that order.', source)
    cells = rng.sample(range(16), rng.randint(5, 10))
    star_count = sum(1 for i in cells if i % 4 == i // 4)
    add(2, 'Selective counting', 'How many stars are on the main diagonal (top left to bottom right)? Ignore stars elsewhere.',
        star_count, [x for x in range(5) if x != star_count][:3], f'The four diagonal cells contain {star_count} stars.',
        '\n'.join(' '.join('*' if i*4+j in cells else '.' for j in range(4)) for i in range(4)))
    add(2, 'Combined transformations', 'First reflect the grid left-to-right, then rotate it 90 degrees clockwise. Which letter ends up in the top-left cell?',
        'I', ['A','C','G'], 'Reflection moves I to the bottom-left, and clockwise rotation moves that cell to the top-left.', 'A B C\nD E F\nG H I')
    return bank


def generate_questions(previous=None, seen=None, rng=None):
    """Pick two distinct types per category; update the supplied session history.

    History resets when a full challenge-type cycle is exhausted. The last game's
    types remain excluded from the first game of the next cycle. With no
    history supplied, only consecutive-game exclusion is guaranteed.
    """
    rng = rng or random
    bank = build_bank(rng)
    previous_kinds = {q.get('kind') for q in (previous or [])}
    previous_prompts = {(q['question'], q.get('diagram')) for q in (previous or [])}
    history = seen if seen is not None else set()
    pools = [[q for q in bank if q['category'] == group and q['kind'] not in history
              and q['kind'] not in previous_kinds
              and (q['question'], q.get('diagram')) not in previous_prompts] for group in GROUPS]
    if any(len(pool) < 2 for pool in pools):
        history.clear()
        pools = [[q for q in bank if q['category'] == group and q['kind'] not in previous_kinds
                  and (q['question'], q.get('diagram')) not in previous_prompts] for group in GROUPS]
    questions = [q for pool in pools for q in rng.sample(pool, 2)]
    rng.shuffle(questions)
    history.update(q['kind'] for q in questions)
    return questions
