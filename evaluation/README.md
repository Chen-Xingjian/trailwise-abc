# Evaluating Trailwise

| Question | Evidence | Interpretation |
| --- | --- | --- |
| How did the original guide compare with the baseline on unseen questions? | [Protocol](../outputs/abc-control-blind-20261125/protocol.json), [16 cases](../outputs/abc-control-blind-20261125/questions.json), [first answers and retrieved IDs](../outputs/abc-control-blind-20261125/first-answers.jsonl), [grades](../outputs/abc-control-blind-20261125/results.json) | The final turn of each case contributed up to two points. RAG scored **15/32**, baseline **13/32**. The four multi-turn cases scored **2/8** and **3/8** respectively. |
| Did the guide retain its repairs on those cases? | [Per-turn replay with build revision](../outputs/abc-control-regression-replay.json) | **32/32** on the same final turns. Original repair-stage grades were reused after answer and evidence identity checks. This replay provides regression evidence. A fresh held-out set would be needed to measure generalisation after repair. |
| What happens during live tool use? | [Three recorded turns](../outputs/weather-stage-gear-first-answers.json) | Weather, stage time and packing were tested in one conversation. The equipment follow-up asked for the date again. The frozen blind comparison used live tools off. |
| How are route switches and follow-ups exercised in code? | [Five-route walkthrough](five_route_walkthroughs.py), [branch checks](compare_chat_branches.py), [regression tests](../tests/test_variant_plans.py) | These checks cover route selection, a detailed plan, day recall and topic changes. They serve a different purpose from blind scoring. |

## Reproduce the reported totals

From the repository root, run `python3 evaluation/summarize_results.py`. This reads the checked-in grades and replay records using the Python standard library. It validates case and turn alignment and prints final-turn and opening-turn scores separately. It performs no model inference or new grading.

## Earlier development evidence

The [eight development questions](development.json) and [export script](build_development_subset.py) describe the six-fact bootstrap. The [R38 samples](../outputs/sample_questions_and_answers.md) document a separate candidate and question set. Their scores have different denominators or cohorts from the portfolio blind comparison.

### Original development protocol

1. Validate the release manifest and report the actual six IDs loaded. Use an explicitly selected release, not a recursive scan of project folders.
2. Check the actual local model connection. Save the model identifier, quantization when known, shared prompt, parameters and release checksum. Do not treat an evidence preview or mock as an LLM run.
3. Run both conditions against the same questions and common scope instruction. Only the RAG condition receives retrieved evidence. Neither condition browses or uses live tools.
4. Save unedited answers, retrieved IDs, latency and errors. A failed or unavailable run stays missing and is not graded as success.
5. Human-grade the shared content rubric. Prefer answers presented in randomized order with condition labels hidden where practical. Store human grades separately from this answer-key file.
6. Report the factual subtotal out of 18 and boundary subtotal out of 6. Analyze RAG retrieval coverage and citation support separately; a baseline answer is not wrong merely because it has no citations.

The boundary questions partly test shared scope instructions. They must not be used by themselves to claim RAG superiority. The six documentary facts are enough to test an implementation, not enough to demonstrate broad planning usefulness, a verified route over 10 km or accident reduction. New rights-cleared complete-route evidence is a later data iteration.
