# Q09 — ReWOO: small-model planning and generalization

## Scientific question

How can ReWOO transfer planning to distilled 7B models while retaining the capability of a much larger planner?

## What the original study did and what the figure supports

The comparison substitutes GPT-3.5, Alpaca 7B and Planner 7B into the ReWOO Planner module and measures zero-shot accuracy on four benchmarks. The paper uses Figure 6 to show that the distilled 7B planners match the 25-times-larger GPT-3.5 on HotpotQA, TriviaQA and StrategyQA. This supports the central contribution of offloading foreseeable reasoning to smaller models for parameter efficiency and scalability. Planner 7B is trained with planning examples from HotpotQA and TriviaQA; its gains over Alpaca 7B on these tasks are 3.5 and 2.1 percentage points. GSM8K and StrategyQA probe transfer beyond the training tasks.

Source: [ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323), arXiv:2305.18323v1; Figure 6, PDF page 8. Caption and relevant experimental context were read on PDF pages 7, 8.

## Full-figure mapping and visual decisions

All twelve bars, model identities and benchmark labels remain. The reconstruction retains fractional accuracy values and uses an explicit zero baseline over 0.0–0.9; the original used a 0.2–0.9 display range. A separate header states the paper's 7B-versus-25-times-larger model comparison. The two fine-tuning gain annotations remain tied to HotpotQA and TriviaQA.

The reconstruction is a **four-task grouped model comparison**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Twelve bar tops are recovered from the 0.2–0.9 source display. Planner 7B was finetuned on HotpotQA/TriviaQA; GSM8K/StrategyQA probe generalization.

The pinned PDF SHA256 is `1847bb42b9efb3a2860ca48edc962ee9c9b7d3e0359887ea596e1b23084de9ff`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
