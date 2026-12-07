# Local demonstration guide

Use fictional requests only. Start the offline demonstration as described in the README:

```sh
DEMO_MODE=1 python3 app.py
```

Open `http://127.0.0.1:8000`. Choose one of the four sample buttons and select **Load prepared example**. These are prepared results, not live AI responses. Offline mode makes no provider call and needs no API key. A request outside the four examples leads to manual review.

For live AI, stop the offline server, configure your own provider key, and run `python3 app.py` as described in the README. A live call needs provider access, may incur charges, may differ from the examples, and can fail validation.

1. Select `Water is leaking under my sink and spreading across the floor.` and select **Load prepared example**. Show the suggestion, supporting excerpts and follow-up questions. Explain that a person checks the content and owns the next action.
2. Select `My sink is broken.` and load the prepared example. Explain the lack of detail. The prepared result shows Undetermined. In live mode, the app asks the model to use Undetermined when urgency is unclear. For a small set of short vague phrases, the app also changes Low or Normal to Undetermined while displaying the original suggestion. This limited rule may not match other vague descriptions.
3. Select `There are sparks coming from my kitchen outlet.` and load the prepared example. Show the independent danger notice. Explain that no alert is sent, and that staff must follow emergency procedures. The app withholds AI-generated questions when the limited danger rule matches and tells staff to follow emergency procedures regardless of the suggested priority. Review all remaining suggestions; the rule can miss hazards and does not assess explanations.
4. Edit a staff-review field, add a next-action note, and select Confirm review. Explain that this does not schedule work or notify anyone.
5. To demonstrate failure without an API key, open a second terminal in the project directory and run:

   ```sh
   env -u DEMO_MODE -u OPENAI_API_KEY -u ANTHROPIC_API_KEY AI_PROVIDER=openai PORT=8001 python3 app.py
   ```

   Visit `http://127.0.0.1:8001` and enter a fictional request. The original request remains on screen, an error appears, and staff can complete a manual review. Press Control-C in that terminal to stop the separate instance.

Keep a record of what actually happens, including failures and corrections. Do not claim that a single successful example proves accuracy or safety. Do not publish personal information or credentials.
