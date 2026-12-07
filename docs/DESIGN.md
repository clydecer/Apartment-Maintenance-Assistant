# Design and traceability

The stakeholder problem is that staff must understand and prioritize requests that may lack useful details. This slice uses staff-entered text and human review; photos, accounts, assignment, scheduling and repair completion are outside the prototype.

| Requirements | Implementation | Evidence |
| --- | --- | --- |
| FR-1 input | Text entry and 1–2,000 character validation | Input tests |
| FR-2–4 category, priority, explanation | AI adapter and structured candidate validator | Mocked checks and selected live OpenAI observations; results are not an accuracy measure |
| FR-5–7 missing details, questions, uncertainty | Candidate fields | Schema checks and selected live examples; broader quality evaluation pending |
| FR-8 review | Editable form and explicit confirmation | Developer confirmed both manual review and a live AI review workflow |
| FR-9 warning | Independent limited phrase check | Unit and endpoint tests; not comprehensive |
| FR-10 errors | Safe error, retained input, manual form | Missing-key and failure endpoint tests; manual fallback confirmed in browser |
| Privacy and human authority | Fictional data notice, local binding, no persistent storage or external actions | Code inspection; provider handling depends on account settings |

Design change: Unlike the Assignment 2 proposal, review state stays in browser memory rather than server session memory. A refresh loses the review. The provider request uses a 25-second socket timeout, not a guaranteed 30-second end-to-end deadline; timing validation remains outstanding. The warning runs client-side immediately and server-side in the response. Neither detects every danger.


Provider change: `AI_PROVIDER=claude` selects Anthropic's Messages API; the default remains OpenAI. Both providers pass candidate responses through the same schema and exact-excerpt checks. This is an implementation change from the original single-provider design. Claude requires live evaluation before its output quality can be claimed.


Reliability change: the application makes at most one additional provider call after an unmatched excerpt. It validates the second response with the same checks and falls back to manual review if validation fails. A retry increases potential API cost and total waiting time.


Safety change: the server removes a limited set of breaker-manipulation questions from the candidate question lists and marks the result so the interface can alert the reviewer. The prompt also discourages electrical manipulation. This pattern check is incomplete, may have false positives, does not evaluate reasons or other hazards, and does not replace staff judgment or emergency procedures.

Priority change: a narrow rule detects certain very short vague descriptions and changes a model suggestion of Low or Normal to Undetermined. The app retains and displays the original model priority and reason and does not lower High or Urgent. The rule does not detect every vague request; priority remains a staff decision. The electrical-question filter was expanded to cover some questions about using other outlets after one appeared in a live response. It remains incomplete.

After a live hazard response asked about unplugging equipment, the app was changed to withhold all AI-generated missing-information and follow-up questions whenever its limited danger-phrase rule matches. It displays a notice to follow emergency procedures regardless of the suggested priority. The model priority is not automatically changed. The rule can miss hazards, may withhold useful questions, and does not assess explanations or other output fields; the revised behavior was tested with simulated responses and requires live evaluation.

## Quality and control traceability

| Quality or constraint | Implementation | Evidence and limitation |
| --- | --- | --- |
| NFR-1 privacy | Fictional-data notice, browser session state and no request logging | Walkthrough and code inspection; provider retention is outside the app |
| NFR-2 security | Localhost server, environment key, 2,000-character limit and HTTPS | Input and error-handling tests; not a production security assessment |
| NFR-3 source traceability | Exact or uniquely case-matched request excerpts, bounded retry | Excerpt tests; matching does not prove the explanation follows from the excerpt |
| NFR-4 review status | Draft, Analyzing, Needs review, Reviewed and Analysis failed in the interface | Staff confirmation and failure walkthroughs; no durable audit log |
| NFR-5 readability | Labels, original text, explanations and edit controls on one page | Developer walkthrough only; no stakeholder usability test |
| NFR-6 response time | 25-second socket timeout per provider request | Target remains unverified end to end; a retry can extend the total time |
| NFR-7 AI operation | Configured external provider, JSON parsing and validation, limited retry | Mocked adapter tests and selected OpenAI live cases; Claude not tested live |
| NFR-8 human authority | Editable review and explicit confirmation; no work dispatch | Manual and AI-assisted review walkthroughs; no real assignments |
| NFR-9 reliability | Safe error, original text remains in page, manual review | Mocked error tests and no-key browser walkthrough |
| NFR-10 retention | Current review held in browser memory; no persistent database | Code review; provider retention is governed separately |


Offline demonstration change: `DEMO_MODE=1` serves four labeled, prepared examples without calling a provider. An unrecognized request goes to manual review. This gives reviewers a key-free way to inspect the interface and review controls; it is not a live LLM test and does not replace live validation.
