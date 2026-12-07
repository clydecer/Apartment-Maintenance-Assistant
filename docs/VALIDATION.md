# Validation notes

## Observations on November 27, 2026

The prototype ran locally without an API key. In a browser, a fictional request stating that there were sparks from an outlet displayed the danger notice before analysis. Selecting Analyze displayed an AI configuration error and a manual review form; the danger notice remained visible. Selecting Electrical and Urgent, entering an explanation, and confirming changed the status to Reviewed. Changing the request to `My sink is broken.` cleared the earlier review and returned the status to Draft. This was a developer walkthrough, not a stakeholder usability evaluation.

The automated test command completed with 10 tests passing. The tests cover input limits, danger phrases, response validation, mocked local endpoint success and failure, and the AI adapter's request, timeout, malformed response, and unsupported-source behavior. The adapter tests use controlled responses and do not contact an AI provider.

## Status after the November 27 tests

No live model call had been run at that point because no API key was configured. Later live OpenAI observations appear below. Continue testing with fictional requests and record the model, date, response time, actual result, and limitations. Check stakeholder priority rules and usability. A phrase match or exact source excerpt does not prove safety or factual correctness. Never include personal data in the test evidence.


## Claude support

The Claude adapter was tested with controlled, mocked responses, including an unsupported excerpt and missing key. Fourteen automated tests passed locally. No live Claude response was tested; model availability, output quality, actual response time, billing, and error behavior against the service remain to be validated.

## Live OpenAI observations

A user reported a live result for a fictional spreading sink leak: Plumbing and High, with an explanation and follow-up questions. A separate vague request, `my sink is broken`, returned Plumbing and Normal while noting that severity was unclear; the priority was judged insufficiently supported. For `There are sparks coming from my kitchen outlet.`, the danger notice appeared, but the response was rejected because a cited excerpt did not match the request. The original model excerpt was not retained, so the exact reason for its mismatch is unknown.

The source-matching code was subsequently updated to tolerate surrounding quotation marks, whitespace, or a unique case-insensitive match, returning the actual original text. Paraphrases and ambiguous matches remain rejected. Seventeen automated tests passed after the change. The change has not yet been tested on a live model response; it may not address this particular failure.


After the user reported another source-excerpt failure, a bounded retry was added: the app requests a corrected response once and still rejects a second unmatched excerpt. Nineteen automated tests passed, including simulated retry success and repeated failure. This change has not yet been verified with a live provider; the retry may incur an additional API charge and increase response time.


## Breaker-question check

A live OpenAI response shared during testing included a question about resetting a breaker after a sparking-outlet report. The prompt now asks the model not to suggest electrical manipulation, and a narrow phrase check removes matching questions from the missing-information and follow-up lists, displays a notice, and retains other questions. A simulated browser test confirmed the notice appeared and the sample breaker question was omitted. Twenty-two automated tests passed, including a mocked provider response. The check does not cover all paraphrases or other response fields and can remove harmless questions; live model behavior after the change remains untested. Staff must review all output.

## Routine request and staff review

On December 5, 2026, a live browser test submitted `One kitchen cabinet door is loose.` The app returned General Maintenance and Normal, citing `kitchen cabinet door` and `loose.` It asked about looseness and possible risks and noted that severity was unclear. The reviewer entered a note to check for immediate risk and confirmed the review; the interface displayed Reviewed and stated no assignment or notification was sent. This is one illustrative run, not evidence that the model reliably prioritizes requests. The running server's exact code revision and selected model were not independently verified for this live test.

The user previously shared a successful live result for a sparking outlet after the source-excerpt retry was added. It suggested Electrical and High, citing the original request, but also asked whether the breaker had been reset. That response motivated the breaker-question filter described above. Whether the successful result required an automatic retry is unknown.

## Vague priority and electrical follow-up updates

After the vague-request priority update, a live test of `my sink is broken` returned Plumbing and Undetermined, with questions about the nature of the fault and possible leaking. The interface did not show an adjustment notice in this run; the model itself returned Undetermined. A simulated response in which the model chose Normal was adjusted to Undetermined, while retaining the original model priority and reason for staff review. The rule matches only a limited set of short patterns and does not reduce High or Urgent. It can miss other vague descriptions and is not a general assessment of risk.

A subsequent live test of `There are sparks coming from my kitchen outlet.` showed the danger notice and returned Electrical and Urgent. The candidate did not display a breaker-reset question, but it did ask whether the resident had tried using other outlets. The prompt and narrow question filter were then expanded to cover some outlet-use wording. A unit test checks the observed question; no live response has yet verified the revised outlet-use filter. The filter can miss paraphrases, remove harmless questions, and does not check all fields. Twenty-six automated tests passed after these changes. These examples do not establish model accuracy or safety in general.

The documented separate no-key demonstration was run locally on port 8001. A fictional loose cabinet request remained visible after analysis failed; the interface offered manual review and confirmed the entered General Maintenance / Normal review without sending an assignment or notification. This checks the documented fallback path, not live provider behavior.

A fresh clone of commit `ab2171eab34e71cd52bc9a4c1c4b2e200cb15c6f` ran all 26 automated tests successfully. A separate local instance started without API keys on port 8002 and displayed the manual-review fallback for a fictional sink request. This verifies the fresh checkout's local startup and no-key path; it does not verify live AI from the fresh checkout.

## Live hazard retest and question withholding

On December 6, 2026, a live OpenAI test of `There are sparks coming from my kitchen outlet.` displayed the independent danger notice and returned Electrical / Undetermined. The response included questions about whether anything had been unplugged and whether the outlet still functioned. This showed that filtering particular breaker and outlet-use phrases was insufficient; the model priority also did not reflect the possible hazard. No claim is made that the model output was safe or reliable.

Afterward, the app was changed to withhold all AI-generated missing-information and follow-up questions when its limited danger rule matches, and to show a notice to follow emergency procedures regardless of the suggested priority. It does not change the AI's priority. In a simulated browser test, the danger and withholding notices appeared, the questions were not shown, and the Undetermined priority remained visible for staff review. Twenty-eight automated tests passed. The updated behavior has not yet been tested with a live model. The phrase-based danger rule may miss hazards, and the check does not filter explanations or assess all other unsafe content.


## Final repository check

A fresh checkout at commit `5f8e59547c5be3352e6b1d83147892c233c5dc38` passed all 28 automated tests. The earlier fresh checkout's no-key browser walkthrough confirmed local startup and manual fallback. The tests do not establish live model safety or accuracy.

## Offline demonstration mode

The local version adds four prepared example results for use without an API key. A browser walkthrough loaded the prepared leak example, confirmed a staff review, displayed the hazard notice for the sparking-outlet example, and showed manual review for unsupported input. These are prepared examples, not live AI responses. The complete automated suite passed 33 tests, including checks that offline mode does not call a provider. These checks do not establish live model safety or accuracy.
