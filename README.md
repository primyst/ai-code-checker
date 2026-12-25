# AI Code Checker

I built this to test Python code written by AI. Each answer runs against test cases, and the first failure gets a label.

```mermaid
flowchart LR
    A[AI answer] --> B[Run each test<br>2 second limit]
    B --> C{Correct?}
    C -->|All tests| D[PASS]
    C -->|First failure| E[Label it]
    D --> F[results.csv]
    E --> F
```

## Results

| Problem | ChatGPT | Gemini |
|---|:---:|:---:|
| Two sum | Pass | Pass |
| Valid parentheses | Pass | Pass |
| Longest substring | Pass | Pass |
| Merge intervals | Pass | Pass |
| Parking fee (my own rules) | Pass | Pass |

This is a small test set, so a pass doesn't prove the code is correct.

## Explore

<details>
<summary><b>How to run it</b></summary>

```bash
python checker.py
```

Results print on screen and are saved to `results.csv`.

</details>

<details>
<summary><b>What the labels mean</b></summary>

| Label | Meaning |
|---|---|
| PASS | Every test passed |
| WRONG ANSWER | A normal test failed |
| MISSED EDGE CASE | An unusual input failed |
| TOO SLOW | A test took over 2 seconds |
| CRASH | The code raised an error |
| BAD OUTPUT | The result couldn't be read |

</details>

<details>
<summary><b>A bug it catches</b></summary>

`answers/two_sum/buggy.py` is a sample I used to test the checker. For `[3, 3]` with target `6`, it returns `[0, 0]`, using the same number twice. The correct answer is `[0, 1]`.

</details>

## Safety

This checker is not a sandbox. Only run code you've read, somewhere with no private files or keys.