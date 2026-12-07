# AI assistance

Codex assisted with the initial application, interface, tests, and documentation based on the Assignment 1 scenario and Assignment 2 design. The developer is responsible for reviewing code, design, test outcomes, provider terms, and claims before submission. Automated tests and manual observations should be recorded separately from proposed tests. No stakeholder interview is claimed. Selected OpenAI outputs were observed live; they are not evidence of overall model accuracy or safety. The design was revised to keep review state in browser memory and expose an explicit manual fallback when the model is unavailable.

## Material review and revisions

- A vague sink request received Normal even though severity was unclear. The prompt and a narrow rule were revised; the rule preserves the model's original priority for staff review and does not downgrade High or Urgent.
- An electrical-hazard response suggested asking about a breaker, and a later response asked about other outlets or unplugging equipment. Phrase filtering alone proved insufficient. The current prototype withholds generated questions when its limited danger-phrase rule matches, with a notice to follow emergency procedures. This is not a complete safety control.
- Some generated source excerpts did not match the request. The implementation retained source checks, tolerated limited formatting differences, and added one bounded retry. A second invalid excerpt is still rejected.

Each revision is a development response to an observed problem, not evidence that all future AI outputs will be correct. Detailed live and simulated observations are in `VALIDATION.md`.


The offline demonstration was added to make local evaluation possible without credentials. Its prepared outputs are labeled as such and must not be presented as live AI results.
