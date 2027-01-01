# PQEP50 PLE style comparison — 2027-01-01

Same installed Qwen4-35B-A3B-Coding-PQEP50 Q5_K_M pruned backbone, alternate PLE tables (stock Q5_0, exact Q8_0, original BF16). Same seven prompts, seed, temperature 0.45, context 12288; initial cap 4096, retry 8192 if invalid. Five earlier matching valid low-cap STOP samples reused (stock four, Q8 one); all other cases generated with the new policy. Five retries did not rescue invalid outputs; all ended normally below 4096. No output geometry repaired. Valid scenes/brushes were rendered in the same native CyberSand Workbench Compatibility renderer on GeForce GT 730; exact native admission and PNG hashes checked. Results are a small matched style study, not model-wide quality or performance evidence.

| PLE | Brushes | Scenes | Total valid |
|---|---:|---:|---:|
| Q5_0 | 4/5 | 1/2 | 5/7 |
| Q8_0 | 5/5 | 1/2 | 6/7 |
| BF16 | 5/5 | 0/2 | 5/7 |

Q8 gave denser root, moss and conduit silhouettes; BF16 finer and more delicate brush shapes; stock Q5 produced the richer pump enclosure, Q8 the more legible standalone machine. The greenhouse scene failed the applicable geometry contract for all three. Q8 is the provisional preferred art generation baseline; individual artwork judgment remains collaborative, not an automatic rating. The source task roster preserves historical original cap fields; the comparison policy above overrides those caps (except reused exact low-cap successes).

- [Matched native brush comparison](PQEP50-PLE-Brush-Comparison.png)
- [Matched native scene comparison](PQEP50-PLE-Scene-Comparison.png)
- [Exact prompt roster](style-tasks.json)

Sheet SHA-256:
- `PQEP50-PLE-Brush-Comparison.png`: `6e861752687ebedac2a731c34e2081b6b0817f5de8dadacd222e31834e37ce43`
- `PQEP50-PLE-Scene-Comparison.png`: `7919c5da4714ea5fb89aa5737f8af681fd28943f74d7d2a139976d9e9014c863`
