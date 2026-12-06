# Validation notes

## Observations on November 27, 2026

The prototype ran locally without an API key. In a browser, a fictional request stating that there were sparks from an outlet displayed the danger notice before analysis. Selecting Analyze displayed an AI configuration error and a manual review form; the danger notice remained visible. Selecting Electrical and Urgent, entering an explanation, and confirming changed the status to Reviewed. Changing the request to `My sink is broken.` cleared the earlier review and returned the status to Draft. This was a developer walkthrough, not a stakeholder usability evaluation.

The automated test command completed with 10 tests passing. The tests cover input limits, danger phrases, response validation, mocked local endpoint success and failure, and the AI adapter's request, timeout, malformed response, and unsupported-source behavior. The adapter tests use controlled responses and do not contact an AI provider.

## Still to validate

A live model call was not run because no API key was configured. Test the live provider with clear, vague, and hazard-related fictional requests; assess the generated output, uncertainty, and follow-up questions; and record the model, date, response time, actual result, and limitations. Check stakeholder priority rules and usability. A phrase match or exact source excerpt does not prove safety or factual correctness. Never include personal data in the test evidence.


## Claude support

The Claude adapter was tested with controlled, mocked responses, including an unsupported excerpt and missing key. Fourteen automated tests passed locally. No live Claude response was tested; model availability, output quality, actual response time, billing, and error behavior against the service remain to be validated.

## Live OpenAI observations

A user reported a live result for a fictional spreading sink leak: Plumbing and High, with an explanation and follow-up questions. A separate vague request, `my sink is broken`, returned Plumbing and Normal while noting that severity was unclear; the priority was judged insufficiently supported. For `There are sparks coming from my kitchen outlet.`, the danger notice appeared, but the response was rejected because a cited excerpt did not match the request. The original model excerpt was not retained, so the exact reason for its mismatch is unknown.

The source-matching code was subsequently updated to tolerate surrounding quotation marks, whitespace, or a unique case-insensitive match, returning the actual original text. Paraphrases and ambiguous matches remain rejected. Seventeen automated tests passed after the change. The change has not yet been tested on a live model response; it may not address this particular failure.


After the user reported another source-excerpt failure, a bounded retry was added: the app requests a corrected response once and still rejects a second unmatched excerpt. Nineteen automated tests passed, including simulated retry success and repeated failure. This change has not yet been verified with a live provider; the retry may incur an additional API charge and increase response time.
