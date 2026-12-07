# Apartment Maintenance Assistant

An AI-assisted coursework prototype for property managers reviewing unclear maintenance requests. It suggests a category, priority, explanations, missing details and questions for a staff member to check and edit. This project is just a starting point, not a fully fleshed out production maintenance or emergency system.

## Privacy and safety

Use **fictional text only**. Do not enter names, addresses, contact details, or real resident information. When AI is configured, the description is sent to the selected provider (OpenAI or Anthropic); check your account's data handling and costs before use. The app has no persistent database. Browser state disappears on refresh or reset; provider retention is separate. The warning list and model cannot detect every emergency. When the limited danger-phrase rule matches, AI-generated questions are withheld and staff are told to follow emergency procedures regardless of the suggested priority. A separate narrow phrase check removes some breaker or outlet-use questions in other cases. These checks can miss hazards and unsafe wording, and do not assess explanations. Follow property procedures and contact appropriate emergency services when needed. The app never assigns workers, sends messages, schedules work, or calls emergency services.

## Run locally

Prerequisites: Python 3.10 or newer and Git. No third-party Python packages are required. To get a fresh copy and start the offline demonstration:

```sh
git clone https://github.com/clydecer/Apartment-Maintenance-Assistant.git
cd Apartment-Maintenance-Assistant
DEMO_MODE=1 python3 app.py
```

On Windows PowerShell, use `$env:DEMO_MODE = "1"` followed by `python app.py` instead of the last command.

Open `http://127.0.0.1:8000`, select a sample request, and choose **Load prepared example**. Offline mode uses four prepared results, not live AI, requires no API key or external provider call, and does not analyze arbitrary requests. An unrecognized request opens the manual-review path. Stop the app with Control-C. If Git is unavailable, choose **Code → Download ZIP** on GitHub, extract the archive, and open a terminal in the extracted folder.

### Use live AI

To use live AI, stop the offline app and set an OpenAI API key in your shell before starting; do not commit the key:

On macOS with zsh, enter the key privately in the same terminal (the pasted key will not appear), then start the app:

```zsh
read -rs "OPENAI_API_KEY?Paste your OpenAI API key: "; export OPENAI_API_KEY
python3 app.py
```

Stop an already-running instance with Control-C before restarting it with a key. Never place the key in the repository or share it in chat.

Optionally set `OPENAI_MODEL` to an available model supporting Chat Completions JSON mode; the default is `gpt-4o-mini`. Calls require network access and may incur charges. Without a key and without offline mode, the app demonstrates the failure and manual-review path. Stop with Ctrl+C. The server binds to localhost only and is not intended for deployment.

### Use Claude instead

Set the provider and enter your Anthropic API key privately in the same terminal before running the app. Do not paste your key into chat, files, or GitHub. Claude API usage may require credits and can incur charges.

```zsh
export AI_PROVIDER=claude
read -rs "ANTHROPIC_API_KEY?Paste your Anthropic API key: "; export ANTHROPIC_API_KEY
python3 app.py
```

The default Claude model is `claude-haiku-5-5`; set `CLAUDE_MODEL` to another supported model if necessary. OpenAI remains the default when `AI_PROVIDER` is not set. Claude output uses the same validation and staff review as OpenAI. Claude is an external provider and its live responses have not yet been tested in this project.

## Demonstration

The app runs locally; there is no public deployment. The [local demonstration guide](docs/DEMO.md) includes normal, vague, hazard, review, and no-key failure paths.


1. In offline mode, select the leak example and choose **Load prepared example**. Inspect the prepared result and its source; it is not an AI response. In live mode, enter a fictional request and select **Analyze request**. Live results vary and must be checked.
2. Edit the staff review fields and confirm. This records review only in the current page and sends nothing.
3. Select the `My sink is broken.` example and inspect the uncertainty and missing information. Changing input clears the old suggestion.
4. Select the sparking-outlet example. A limited phrase check shows a notice even without AI. This list is not exhaustive.
5. Run without a key to see failure and manual review.

## Architecture

```text
Staff -> browser -> input checks -> AI adapter -> selected AI provider
         |              |                |
         | risk notice  |     validate schema and source excerpts
         +--------------+----------------+
                        -> staff edits -> confirm review
```

The Python server hosts the interface locally. In live mode it forwards fictional descriptions to the selected AI provider; offline mode loads prepared examples without a provider call. Current review state remains in browser memory. The validator checks required fields, approved labels, bounded lists, and literal excerpts. If an excerpt does not match, the app makes at most one additional provider request asking for exact quotations; this may add cost and delay. If it still cannot verify the response, manual review remains available. Matching text does not prove a reason is supported: staff must judge it. The original suggestion stays visible separately from edits. A narrow rule changes a Low or Normal priority to Undetermined for certain short vague requests, while displaying the model’s original priority; it does not detect all vague requests or lower High or Urgent.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Tests cover boundaries, offline examples and labeling, danger phrases, candidate validation, mocked endpoint responses, and the AI adapter with controlled responses. A developer also walked through the manual fallback in a browser. See [validation notes](docs/VALIDATION.md). Live OpenAI examples have been observed; the latest hazard-question withholding change has only been tested with simulated responses. Claude has not been tested live.

## Limitations and next steps

- AI can miss danger, invent facts, misclassify, or suggest the wrong priority; the warning phrase list is deliberately small.
- Priority rules and usability have not been confirmed with a property manager.
- This localhost demonstration lacks authentication, durable audit history, resident accounts, notifications, deployment and production privacy safeguards.
- Interview a stakeholder, test a wider set of fictional requests, measure timing, and record real model observations before making claims.

See the [solution design report PDF](docs/Solution-Design-Report.pdf), [design and traceability](docs/DESIGN.md), [the demonstration guide](docs/DEMO.md), and [AI assistance](docs/AI_ASSISTANCE.md). Repository: https://github.com/clydecer/Apartment-Maintenance-Assistant
