# Lecture 8 — Quality gates and experiment tracking

## Exercise

I ran the same three questions with `gemini-3.5-flash-lite` on my fork at `d2ade01`. MLflow recorded the following runs in `lec08-gate`.

| Run                | Unit tests | Regression cases passed | Valid citations | Search errors |
| ------------------ | ---------: | ----------------------: | --------------: | ------------: |
| `original`         |      29/29 |                     3/3 |             3/3 |             0 |
| `without-citation` |      29/29 |                     0/3 |             0/3 |             0 |
| `restored`         |      29/29 |                     3/3 |             3/3 |             0 |

The first question showed why. In the failed run, the search returned Lecture 1 pages 34, 51 and 54. The answer mentioned pages 34 and 54, but it left out the required PDF citation format. Both `citation` and `expected_lecture` failed because the gate uses the same pattern to identify the lecture. A zero citation score can therefore mean that the parser missed a reference, even when the answer used retrieved pages.

## Homework

### Basic — Would I use the backup model?

Yes, as a temporary fallback for these questions, with retries and a limit on waiting time. I changed only `AIE_MODEL` between `original` and `backup-model` and ran the backup three times. All nine answers passed.

| Metric                |       Course baseline |       My original run |         My backup run |
| --------------------- | --------------------: | --------------------: | --------------------: |
| Model version         | gemini-3.5-flash-lite | gemini-3.5-flash-lite | gemini-3.1-flash-lite |
| Passed                |                   9/9 |                   3/3 |                   9/9 |
| Citation rate         |                  100% |                  100% |                  100% |
| Mean latency          |                2.59 s |                2.44 s |                3.09 s |
| Median latency        |            Unreported |                2.55 s |                2.41 s |
| Maximum latency       |            Unreported |                2.91 s |                6.87 s |
| Requests per question |                  2.33 |                  2.33 |                  2.44 |
| Total input tokens    |                31,980 |                 9,877 |                29,323 |
| Total output tokens   |                 1,864 |                   803 |                 2,257 |

The backup used about 3,258 input and 251 output tokens per question, compared with 3,292 and 268 in my original run. The last question hit a rate limit and succeeded after a 30-second wait.

### Advanced — Testing the quality gate on a pull request

I opened [PR #7](https://github.com/Pandids3/lecture-ai-engineering-2026/pull/7) from `lec08-gate-test` into `main` on my own fork. The workflow ran automatically when I opened the PR and again when I reverted the one-line change to `app/agent.py`.

| GitHub Actions run                                                                                               | Stage 0 | Stage 1 | Search errors | Result |
| ---------------------------------------------------------------------------------------------------------------- | ------: | ------: | ------------: | ------ |
| [Citation instruction removed](https://github.com/Pandids3/lecture-ai-engineering-2026/actions/runs/49228330912) |   29/29 |     0/3 |             0 | Failed |
| [Instruction restored](https://github.com/Pandids3/lecture-ai-engineering-2026/actions/runs/49228456161)         |   29/29 |     3/3 |             0 | Passed |

I checked that Stage 1 actually ran both times. Without the Actions secret, the workflow would have skipped Gemini and the first run could have appeared green. The logs showed that every search succeeded, but all three answers failed the citation and expected-lecture checks. Restoring the instruction fixed both checks without changing the tests or the evaluation data.
