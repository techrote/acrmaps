# PQEP50 PLE tile comparison — 2027-01-01

Matched four 32×32 tile themes each with stock Q5, Q8 and BF16 PLE on the same PQEP50 backbone. CPU 12 threads, context 12288, temperature .45, same per-case seed; each unsuccessful case retried at 8192 after 4096. No strict seam successes (0/12); ten failed shape bounds/operation-count validation. The two geometry-valid vents were repeated with unchanged operations at offsets 0 and 32 in each axis and rendered through actual native GT 730 Compatibility, not Vulkan. Both remain seam rejects. Q8 x0/32, y32/32 differing edge pixels; BF16 x0/32, y28/32. No repairs or substitutions. No physical claims.

Weighted fresh decode/prompt tokens per second across all attempts: stock Q5 9.78 / 53.69 (5438 decoded), Q8 10.62 / 54.10 (5088), BF16 9.44 / 52.91 (4862). Differences are descriptive rather than causal due to varying generated lengths and runtime load.

[Actual comparison](comparison.png) · [Exact prompts and seeds](prompts.json)

Render sheet SHA256 `48f5d35ab5aba1d4c64d4b31e8c12e9c075396dde8750afaff2b9a99d4406516`.
