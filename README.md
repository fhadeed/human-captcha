# Human CAPTCHA v10.0 — Out of Sync / Experiment Edition

Same questions. Different minds. A six-question interactive human–AI comparison focused on answer divergence, shared mistakes and complementary successes rather than competition.

## Run locally
Requires Python 3.10+.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL shown in the terminal (usually http://localhost:8501).

Offline demo works without a key and explicitly labels simulated answers. For a live comparison, enter your own OpenAI API key in the sidebar, uncheck offline demo, and select an AI model available to your API account. API charges may apply. The app does not save the key to disk. No human answers or answer key are included in the API request.

## Deploy to Streamlit Community Cloud
The app runs on [Streamlit Community Cloud](https://streamlit.io/cloud) without code changes. Cloud installs `requirements.txt` and applies the dark theme from `.streamlit/config.toml` automatically.

1. **Push the code to GitHub.** Create a repository (public, or private if you grant Streamlit access) and push this folder. Include `app.py`, every other `.py` module, `style.css`, `requirements.txt` and the `.streamlit/` folder. Leave out `__pycache__/`. If the app is inside a subfolder of a larger repo, that is fine: you give the path to `app.py` in step 3.

   ```sh
   git init
   git add app.py diagrams.py game.py generator.py insights.py visuals.py style.css requirements.txt README.md .streamlit/config.toml
   git commit -m "Human CAPTCHA v10"
   git branch -M main
   git remote add origin https://github.com/fhadeed/human-captcha.git
   git push -u origin main
   ```

2. **Sign in.** Go to https://share.streamlit.io and sign in with GitHub. Authorize Streamlit to read your repositories.
3. **Create the app.** Click **Create app**, then **Deploy a public app from GitHub**, and fill in:
   - **Repository:** `<your-user>/<your-repo>`
   - **Branch:** `main`
   - **Main file path:** `app.py`, or `path/to/app.py` if it is in a subfolder
   - **App URL** (optional): choose a custom `*.streamlit.app` subdomain
4. **Advanced settings** (optional): choose a **Python version** of 3.10 or later. Leave **Secrets** empty. See the API key note below.
5. **Deploy.** Click **Deploy**. The first build takes a few minutes. You can follow progress in the log panel, and it shows install or import errors there too.
6. **Update.** Every push to the chosen branch redeploys the app automatically. To reboot it, change settings or delete it, use the app's **⋮** menu in your workspace at https://share.streamlit.io.

**API key on a public deployment:** visitors should paste their own OpenAI key into the sidebar, just as they would when running locally. Offline demo mode needs no key. **Do not add `OPENAI_API_KEY` to the app's Secrets.** Community Cloud exposes root-level secrets as environment variables. The sidebar pre-fills the key field from `OPENAI_API_KEY`, which sends your key to every visitor's browser and charges their API usage to your account. If you need a shared key, make the app private (**Settings → Sharing → Only specific people can view this app**). Even then, the key still reaches every viewer's browser.

**Troubleshooting:**
- `ModuleNotFoundError`: check the module is listed in `requirements.txt` and that every local `.py` file was pushed.
- The theme or styling is missing: check `.streamlit/config.toml` and `style.css` were committed next to `app.py`. If `app.py` is in a subfolder and the dark theme still does not load, also copy `.streamlit/config.toml` to the repository root.
- The app sleeps after a period without traffic. Click **Yes, get this app back up!** on the sleep page to wake it.

## Experiment-first interface
The dark theme and neutral six-question progress indicator remain. Extra points, combos, achievements, personal bests, winner announcements, player ranks, game modes and the speed timer have been removed. All questions are untimed. There is no correctness feedback during play or before the final reveal. The app retains raw correct-answer counts for research purposes only; these are in the collapsed **Accuracy and category evidence** section, below the visualizations and lessons. The answer breakdown also remains available.

After the last question, choose **Reveal the mismatch**. The results begin with the evidence-based divergence summary from v8, including the most divergent category (or ties/no divergence), the exact challenge types each side alone solved or both missed, and a qualified takeaway. Then three visualizations appear:

1. **Answer divergence:** proportion of different answers overall and two question segments per category. Each segment labels the actual question number and whether the answers matched. Disagreement is distinct from correctness.
2. **Answer map:** six rows with the challenge type, the selected human and AI option letters, correct/incorrect markers, and an explicit agreement column. The question review provides the full answer text and correct explanation.
3. **Complementary outcomes:** stacked bars overall and by category, partitioning questions into both correct, human only correct, AI only correct and neither correct. Counts and colors are explained by the legend. The chart identifies questions that at least one side answered correctly, but does not claim we have a way to automatically choose the correct answer.

The visualizations are generated locally from the same comparison data as the summary. They use HTML/CSS, with no extra API calls, JavaScript chart dependencies or external assets. All are responsive, with a locally scrollable answer table on narrow displays.

The **What did we learn?** section follows the charts. It explains complementary successes, shared errors, the limits of agreement and the need for independent verification. Accuracy is intentionally secondary to understanding differences.

## Question variety and diagram rendering
Each game draws six distinct challenge types from a bank of 84: two logic and numbers, two language and context, and two visual and attention. Questions and answer options are shuffled. Six types generate randomized values or diagrams; the remaining 78 are curated, self-contained puzzles. Each type appears once over a fourteen-game rotation in the same browser session. After that, the pool resets without repeating the immediately preceding game's types. A fresh browser session starts a fresh rotation. The six questions stay fixed during a game, including API retries.

Visual tasks use text/symbol diagrams so the human and live AI receive the same information. The v9.1 grid fix is retained: explicit HTML rows, monospaced characters and preserved spaces in gameplay and answer review. The original diagram sent to the model is unchanged.

## AI model dropdown
The inherited curated model list is GPT-6 Luna (default), GPT-6.1 Terra, GPT-6.2 Sol, GPT-6.2 Astra, GPT-5.4 mini and GPT-4.1 mini (legacy). The list is not fetched from your account; consult https://developers.openai.com/api/docs/models/all for availability and pricing. Model access and billing depend on your API account. The chosen API model ID is stored with each completed result. Changing the dropdown afterward does not relabel the previous game. If an API request fails, select another available model and retry; your questions and answers remain intact. Offline mode makes no API request, disables model selection and labels the AI as simulated. The model API contract is unchanged from v9.1.

## Interpreting the experiment
Mismatch is the percentage of selected options that differ, not a score of intelligence or an accuracy gap. Both sides can choose the same wrong answer or different wrong answers. A correct answer by one side does not establish how that answer was reached. Offline results demonstrate the interface only and must not be used as evidence of AI performance.

Only six multiple-choice questions (two per category), one human and one AI are represented in a run. A single question changes the category divergence rate by 50 percentage points. This is not a validated intelligence or visual-perception test. For meaningful conclusions, repeat live comparisons with more participants and models using matched questions, and report the sample sizes, accuracy and divergence. Do not assume that shared success establishes identical reasoning or that different answers reveal private thought processes.

## Testing
```sh
python -m unittest -v
```
46 automated tests pass, including question variety and answer keys, model selection, diagram layout preservation, evidence-first report generation, 250 randomized visualization-data comparisons, agreement/correctness edge cases, no reward state, hidden correctness, replay, duplicate-click protection, mocked live API requests and API error recovery. Removed arcade-only tests were replaced with new visualization and experiment-flow tests. The generated chart HTML/CSS was checked in Chromium at 320px and 960px across four representative answer outcomes (8 layout checks), plus a rendered report-order check. Full Streamlit browser integration and real API execution were not tested because Streamlit and the OpenAI SDK are not installed in the build environment.

Local smoke test: run the app, complete an offline game, verify neutral progress and the absence of timers and rewards, reveal the divergence report and inspect all three charts, expand accuracy and answer review, and play again. Then use a valid API key and a supported live model to verify the real comparison. No new dependencies are required.

## Demo pitch
Machines used to ask us to prove we were human. Now we ask humans and AI the same questions to find where their answers are out of sync. The goal is not to pick a winner, but to learn how different perspectives can help us identify mistakes and reason more carefully.
