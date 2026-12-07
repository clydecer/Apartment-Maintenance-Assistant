# Local demonstration guide

Use fictional requests only. Start the prototype as described in the README; a configured provider key and available API credits are needed for live suggestions. The model's output may differ from the examples below and may fail validation. API calls and the optional one-time retry may incur charges.

1. Enter `Water is leaking under my sink and spreading across the floor.` Select Analyze. Show the suggestion, supporting excerpts and follow-up questions. Explain that a person checks the content and owns the next action.
2. Enter `my sink is broken`. Explain the lack of detail. The app asks the model to use Undetermined when urgency is unclear. For a small set of short vague phrases, the app also changes Low or Normal to Undetermined while displaying the original suggestion. This limited rule may not match other vague descriptions.
3. Enter `There are sparks coming from my kitchen outlet.` Show the independent danger notice. Explain that no alert is sent, and that staff must follow emergency procedures. The app withholds AI-generated questions when the limited danger rule matches and tells staff to follow emergency procedures regardless of the suggested priority. Review all remaining suggestions; the rule can miss hazards and does not assess explanations.
4. Edit a staff-review field, add a next-action note, and select Confirm review. Explain that this does not schedule work or notify anyone.
5. To demonstrate failure without an API key, open a second terminal in the project directory and run:

   ```sh
   env -u OPENAI_API_KEY -u ANTHROPIC_API_KEY AI_PROVIDER=openai PORT=8001 python3 app.py
   ```

   Visit `http://127.0.0.1:8001` and enter a fictional request. The original request remains on screen, an error appears, and staff can complete a manual review. Press Control-C in that terminal to stop the separate instance.

Keep a record of what actually happens, including failures and corrections. Do not claim that a single successful example proves accuracy or safety. Do not publish personal information or credentials.
