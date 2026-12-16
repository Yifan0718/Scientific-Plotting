# P023 — Flamingo: a Visual Language Model for Few-Shot Learning

## Contribution and complete reading scope

Flamingo connects pretrained, frozen vision and language models through a trainable Perceiver Resampler and interleaved gated cross-attention blocks. The resampler compresses variable-size image/video features to a fixed token set; a causal per-image mask supports arbitrarily interleaved visual and textual prompts; training on interleaved webpages plus image/video pairs enables adaptation by examples in the prompt. These mechanisms, rather than an assortment of chat screenshots, are the contribution a method figure must convey.

Read the complete **54-page official NeurIPS 2022 Supplemental PDF**, which contains the 21-page main paper followed by Appendices A–G. The older 21-page main-only file was insufficient for this record. Source SHA256: `bc350bc96c76cfa2bb9fe1f42ca7583becb1aa90a3bf939f04a0f18248044538`. The 54-page file was read in full, including references, checklist, model card, all datasheets and visual credits. Every scientific figure/table was actually displayed; multi-page tables were examined on every page. Confirmed inventory: 13 numbered figures, 16 numbered tables, and 2 unnumbered explanatory/prompt listings = 31 reading items. T3 was missed by the automatic caption detector and manually recovered. F4/F5's pseudocode is part of its corresponding whole figure, not a second item or reproduction.

Sources: [official proceedings](https://proceedings.neurips.cc/paper_files/paper/2022/hash/960a172bc7fbf0177ccccbb411a7d800-Abstract-Conference.html); [complete official Supplemental PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/960a172bc7fbf0177ccccbb411a7d800-Supplemental-Conference.pdf). All page references are to that 54-page PDF.

## Full-paper interpretation and experimental contracts

Sections 1–2 establish why contrastive scores alone do not provide open-ended generation, then define autoregressive text prediction conditioned on preceding visuals. Frozen NFNet-F6 features are resampled to 64 latent tokens. The Perceiver uses temporal embeddings, without explicit spatial grid positional embeddings, and concatenates latent-derived keys/values with visual-derived keys/values. Each new cross-attention and feed-forward residual branch is gated with a layer-specific scalar initialized to zero, so initialization preserves the frozen language model's behavior. Vision tokens supply cross-attention keys/values; language states supply queries. The 3B/9B/80B family changes the LM size and cross-attention insertion frequency, not the resampler size.

The per-token cross-attention sees the immediately preceding image/video. Earlier visuals can still influence later tokens through language self-attention. Training on M3W uses at most five images per sequence; evaluation can use up to 32 examples. This does not imply unlimited effective context: VisDial is capped at 16 shots because its dialogues are long. M3W training additionally randomizes whether text aligns to the previous or next image; the fixed previous-image inference mask and the augmentation are different settings.

M3W comprises about 43.3M interleaved documents, 185M images and 182GB text; ALIGN contains 1.8B image/text pairs, LTIP 312M image/text pairs, and VTP 27M video/text pairs. Loss weights are 1.0/.2/.2/.03, with accumulated gradients rather than round-robin updates. The vision encoder has separate contrastive pretraining. Main training uses 320×320 visual inputs and eight video frames at 1 FPS; the reported benchmark inference uses 30 frames at 3 FPS with interpolated temporal embeddings. Fine-tuning experiments use 480×480 images and additionally unfreeze the vision encoder while keeping underlying LM blocks frozen.

The 16 principal benchmarks contain five DEV tasks used for design choices and eleven held-out tasks. ImageNet and Kinetics700 add two classification evaluations, explaining the model card's total of 18. DEV support/query splits are separate from final support/query splits. Generative quantitative evaluation uses beam width three; qualitative examples use greedy decoding. Most reported zero-shot generative results retain two text-only examples without support images, while closed-ended scoring does not require them. RICES selects a prompt from a larger support pool; shots per class, total pool size, and prompt length are distinct. Six prompt permutations are used for the stated ensemble.

The strongest few-shot model exceeds the displayed fine-tuned baseline on six of the fifteen tasks with such a baseline; RareAct has none. T1's caption says seven, whereas the introduction, F2, model card and actual six comparisons agree on six. Results are historical paper claims, not a present-day leaderboard. Main model training is not repeated across seeds; uncertainty is not recoverable from smooth plotted lines. The bias test in T12 is per-sample, not a substitute for model-seed error bars.

Appendices A/B supply architecture, prompt construction, datasets, deduplication scope, training/evaluation, extra classification/fine-tuning results and ablations. The deduplication procedure does not cover all datasets: M3W was not removed against benchmarks, with 125 exact duplicates reported among detected candidates; VTP was not deduplicated, and certain image benchmarks were added after training. Appendix C supplies selected examples; D examines failures and interpretation limits; E/F provide the complete model card and datasheets; G attributes visual assets. Proprietary code/data are explicitly not released, so this is a complete reading of the published material, not a claim of training-model reproducibility.

## F1 — Prompt/completion examples and dialogue (p2)

Nine upper rows show few-shot tasks spanning object/geographic knowledge, paintings, OCR, arithmetic, synthetic-image description, French verse, counting, interleaved identities and a video sequence. Four lower dialogue columns show successive questions about images and image comparisons. Gray inputs and pink outputs create a consistent encoding across modalities. Preserve every row and dialogue when reproducing this whole figure, including the exact English/French text and distinctions between support input, query and completion. The examples are selected model outputs, not independently verified ground truth or a success-rate estimate. The lower conversations depend on the separate three-image dialogue prompt in UL2, hidden from this visual. Reuse the paired input/output structure, but allow enough width for dialogue and avoid counting each example as a new figure. The small flamingo icon marks speaker identity; it carries no algorithmic mechanism.

## F2 — Relative performance and model/shot scaling (p3)

The left plot normalizes each task to its fine-tuned baseline at 100%, shows Flamingo in pink and available previous few/zero-shot results in gray, and orders tasks by relative Flamingo result. The right plot shows aggregate performance against shots for three model sizes. The common 100% reference makes heterogeneous metrics comparable without pretending their raw units match. Preserve the per-task normalization denominator, missing baseline entries, omission of RareAct and the complete two-panel composition. Gray and pink bar regions are overlaid absolute performances, not additive contributions. The right axis begins at 60%; this is acceptable for a line comparison if the scale stays explicit, but it must not be read as a zero-based bar magnitude. No error bands are reported. The VisDial cap and zero-shot textual conditioning belong in the accompanying protocol note.

## F3 — Architecture overview (p4)

Dog/cat examples feed frozen vision encoders and trainable resamplers, whose outputs condition gated blocks interleaved with frozen LM blocks. Blue plus snowflake indicates pretrained/frozen; lavender denotes trainable modules; a pink output shows generated text. This is a strong contribution-first figure because the new bridge components stand out while the reused backbone stays visible. Preserve both modalities, repeated block structure, frozen status, tokenized interleaving and autoregressive output direction. Do not interpret schematic wires from multiple images as unmasked all-image attention: F7 supplies the actual masking rule. Reuse the combined color/symbol legend and explicit data examples; keep captions outside the diagram and replace rasterized labels with native text during reconstruction.

## F4 — Gated cross-attention detail and pseudocode (p5)

A compact repeated block expands into residual cross-attention, tanh gates, feed-forward, and frozen self-attention/feed-forward branches, with matching pseudocode beside it. The overview/detail/code triptych makes structure and computation mutually checkable. Preserve Q from language Y, K/V from vision X, separate zero-initialized gate scalars, residual additions and frozen LM operations. The source's tiny code is not readable at all final widths; a full-width layout or an enlarged code panel is preferable to uniformly shrinking everything. Pseudocode and diagram are one figure. A reusable mechanism figure should allow readers to trace every equation/code operation to a corresponding edge or block.

## F5 — Perceiver Resampler (p23)

Video frames become spatial grids, receive time embeddings, flatten into a sequence, and interact with learned latent queries through repeated attention/FFW layers. Pseudocode states that K/V concatenate visual features and current latents; the residual paths preserve latent state. The diagram draws five output queries for illustration, while the model uses 64. Preserve that distinction and variable input/fixed output property. Colored feature grids and token columns communicate cardinality better than generic boxes. Reuse tensor-shape annotations, a time arrow and repetition brackets; do not add unsupported spatial position embeddings or treat the drawn five tokens as the implementation value.

## F6 — Gate evolution by depth (p24)

Two aligned line panels show absolute tanh gate magnitude for 24 layers over normalized training progress, separately for attention and FFW. The ordered color ramp encodes layer index and both axes have the same 0–1 domain. This allows comparing saturation patterns: many FFW gates approach one while attention gates vary. Preserve absolute values, branch identity and all 24 curves; a curve is not a seed replicate, and no uncertainty band is implied. Larger gate magnitude alone does not prove larger functional contribution because pre-gate activation scales differ. Reuse shared axes and an ordered legend, but improve legend width or use a labeled color scale to avoid 24 tiny categorical swatches.

## F7 — Image/text masking (p24)

A webpage is serialized into tokens with image/chunk tags; aligned image indices and a two-row mask connect text positions to the dog/cat visual tokens. Dark cells mean visible and light cells masked. This figure exposes a crucial constraint absent from the high-level architecture: only the latest visual input is directly cross-attended. Preserve prefix positions with index zero, the image transition boundaries, and the distinction between a mask and learned attention weights. Reuse this aligned sequence-plus-matrix design for causal multimodal conditioning. A reconstruction should enlarge token labels and matrix cells rather than blurring the mechanism into a decorative heatmap.

## F8 — Few-shot prompt construction (p25)

Two rows contrast caption-style vision-to-text and question-answering prompts, each showing support examples, a separate query and the exact serialized prompt. Green template tokens and red response text identify formatting and supervised output. The query's answer is deliberately incomplete. Preserve image markers, EOC boundaries, support order and the location of the unanswered query. Reuse bracketed support/query grouping and native monospace serialization. This figure is particularly useful for preventing accidental inclusion of a query answer or support image omission; the two rows are one original figure.

## F9 — Three training sample formats (p26)

The side-by-side image/text pair, video/text pair and interleaved webpage examples explain N and T independently: N=1/T=1, N=1/T>1 and N>1/T=1. The video frame stack and multi-image webpage carry actual semantic distinctions. Preserve the tensor dimension order [N,T,H,W,C] and distinguish dataset types from individual dataset names—ALIGN and LTIP share the paired-image type. Reuse concrete sample snippets with consistent borders and a short shape line rather than generic file icons. This is a format taxonomy, not a plot of dataset mixture proportions.

## F10 — Single-image qualitative examples (p39)

A three-by-three set pairs each visual question/completion with the actual image: media capacity, unusual elephant transport, a flag, nutrients, mosquito netting, holiday inference, book OCR, food and film knowledge. Gray/pink blocks maintain F1's input/output convention. Preserve all nine and their selected-example status. Some answers rely on general knowledge or plausible inference beyond directly visible pixels; label them as model outputs rather than guaranteed visual facts. Reuse consistent image areas and vertically aligned output blocks. The full page is one figure, and asset credits in Appendix G remain relevant to reuse.

## F11 — Dialogue examples (p40)

Eight conversation columns demonstrate successive questions, visual comparison, OCR, correction and object reasoning. Actual examples include the dog, street signs, Stroop cards, polygons, knitted food, damaged sofa, retail card and robot scene. Alternating gray/pink utterances and speaker icons make turn identity clear, while the irregular column heights reflect real conversation length. Preserve the initial hidden three-image prompt disclosure and the fact that no separate dialogue fine-tuning was used. The model's explanation of an answer is generated language, not verified access to internal reasoning. Reuse a stable dialogue grammar, show user corrections explicitly, and avoid compressing longer transcripts into unreadable text merely to force equal cards.

## F12 — Video qualitative examples (p41)

Six rows show the complete frames supplied to the model, the question and generated completion. Examples cover weighing a puppy, game-object pickup, a lifted bowl, objects across a camera pan, text across a scan and temporal order after a ball strike. All displayed frames were visually examined; this record does not claim viewing an unprovided original video. Preserve frame order, sampling representation and the distinction between the shown frames and a continuous full-rate video. Reuse filmstrip rows with one answer per row and sufficient size for the decisive object or temporal transition. Six rows and their frames remain one figure.

## F13 — Three failure types (p42)

The same input/output layout shows a blank phone screen prompting a hallucinated message, a food image paired with an irrelevant window question, and an unknowable texting recipient. The fixed layout makes differences in failure mechanism easy to compare. Preserve these as failures; do not silently “improve” the generated answers in a faithful reproduction. Reuse a trio of evidence-grounded cases labeled hallucination, irrelevant prompt and insufficient information, while keeping labels outside the quoted model output. These examples justify a concrete visual-grounding check in a workflow, rather than a generic warning unrelated to the task.

## T1 — Sixteen-task comparison (p7)

Model/shot groups, vertically rotated task labels, modality markers and a subdued fine-tuned baseline row pack many metrics into one table. Bold indicates best few-shot, underline best overall. Preserve these two ranking meanings, every missing entry and the source's raw units; CIDEr and accuracy cannot be averaged directly. The displayed fine-tuned comparisons yield six superior tasks, conflicting with the caption's seven. NextQA is mistakenly labeled I here but is correctly described as video in T6 and the dataset discussion. Preserve/source-note such inconsistencies instead of silently changing provenance. Reuse grouped rows and a metric dictionary; split the table in a redesign when the final-width font becomes too small.

## T2 — Fine-tuned results (p8)

Nine tasks, some with multiple official splits, compare 32-shot, fine-tuned and historical SotA. Five tasks improve over the displayed SotA under the paper's settings. Daggered baselines involve ensembles or task-specific metric optimization. Preserve split-specific cells, the dagger meaning and the fact that fine-tuning uses much more labeled data and different trainable components. Reuse split subheaders and explicit regime labels; do not place these values on a single few-shot curve as though only the number of examples changed.

## T3 — Main ablations (p8)

Eight grouped ablation categories state the baseline setting, changed setting, parameter count, step time, five raw metrics and normalized overall score. This is a useful experimental-design table because each row's intervention is explicit. Preserve the short-training Flamingo-3B/four-shot DEV protocol and comparison to the top baseline, not adjacent rows. All step times mean updates accumulated over the training datasets. Overall score is the mean of ratios to SotA, not raw-metric accuracy; reported differences are percentage points of that normalized score. Reuse grouped separators, metric direction arrows and a visible reference row. Numeric rank alone does not isolate architecture when parameter count or data also changes.

## T4 — Transformer hyperparameters (p25)

Three column groups distinguish Resampler, GATED XATTN-DENSE and Frozen LM, each with layers, dimension, heads and activation. It shows fixed resampler architecture alongside scaling language/cross-attention components. Preserve Squared ReLU versus GeLU and MLP width 4D. For 80 LM layers, insertion before every seventh starting at the first yields twelve new blocks; do not round this down by integer division. Reuse grouped headings with a symbol glossary and aligned numeric columns.

## T5 — Frozen/trainable parameter allocation (p28)

Columns separate frozen language/vision from trainable cross-attention/resampler, with model-sharding status and rounded totals. This clean distinction is more informative than a single model-size badge. Preserve 435M vision and 194M resampler across all sizes and the 1/every-fourth/every-seventh insertion frequencies. Narrative 1.4B/1.8B added-parameter figures approximately include the resampler alongside the 1.2B/1.6B cross-attention counts; do not confuse module-only and total added parameters. Reuse this budget decomposition to explain what training actually updates; totals are rounded, not exact integer sums.

## T6 — Evaluation protocol map (p31)

The table maps 18 datasets to image/video, DEV status, generative versus candidate scoring, custom prompts, evaluation split and metric. It is a protocol table, not a performance leaderboard. The separate ImageNet/Kinetics rows explain why the full evaluation count exceeds the main sixteen-task table. Preserve all metric definitions, including NDCG, ROC AUC, WUPS, mWAP and top1/5 average. Reuse this map as a required companion to a heterogeneous aggregate plot; blank check cells mean no, not missing performance.

## T7 — Classification, retrieval selection and ensembling (p33)

Rows separate prompt length from shots/class, identify RICES and ensembling, and give ImageNet top-1 and Kinetics top1/5-average metrics. This exposes the larger support pool needed for retrieval selection. Preserve the random row, pool versus prompt distinction and six-permutation ensemble protocol. Increasing a prompt from eight to sixteen at one shot/class is not strictly monotonic for the largest model's ImageNet score (71.9 to 71.7). The strongest Flamingo classification still trails specialized contrastive baselines. Reuse distinct budget columns and avoid calling a 16-example prompt a 16-example total annotation budget when it was selected from thousands.

## T8 — Expanded fine-tuning comparison (p34)

This table adds individual models and separates restricted single-model/no-metric-optimization SotA from unrestricted results. Bold and underline retain different comparison sets. Preserve official split labels and missing results rather than copying one score across valid/test variants. The prose says 67.3 for the 32-shot VQAv2 reference whereas T1/T2/T8 show 67.6; use the table provenance and flag the difference. Reuse explicit comparator eligibility groups when an ensemble or a directly optimized metric changes fairness of comparison. It overlaps T2 but remains a distinct table-reading item, never an extra original-figure reproduction.

## T9 — Contrastive retrieval evaluation (p35)

Nested dataset/direction headers distinguish Flickr30K and COCO, image-to-text and text-to-image, each with Recall@1/5/10. Bold highlights best values. These are results of the separately pretrained contrastive model, not Flamingo's generative output scores. Florence remains higher on Flickr image-to-text R@1/5, so a broad prose claim must not become “wins every cell.” Preserve direction and denominator, tie markings and absent values. Reuse hierarchical headers with short labels and a caption identifying the evaluated component.

## T10 — Extended ablations (p35)

Seven groups test resampler size, mask scope, image-placement probability, LM pretraining, vision freezing, text co-training and public-data alternatives. The source's 4.70s/5.34s starred times were multiplied by four because those runs used four times as many chips; they are compute-normalized times, not directly observed equal-hardware wall times. Preserve that adjustment. The C4 row displays MSVDQA 60.6, while its overall score is 62.8 and prose claims deterioration. Applying the stated normalization to the displayed cells yields about 75.17, so the row is internally inconsistent; retain source values with a note and do not infer a corrected cell. The baseline recomputes to about 70.62 against printed 70.7; that small difference is also recorded. Reuse explicit baseline interventions, resource footnotes and a checked aggregate formula.

## T11 — Contrastive dataset mixing (p37)

Five rows compare LTIP, ALIGN and three mixture strategies using a small NFNet-F0/BERT-mini model. The accumulation row is strongest across the shown metrics, while merged data can be worse than a single dataset. Preserve this small-model setup; its values are not the final NFNet-F6 scores in T9. “Gradient calculation steps” differ from parameter updates under accumulation. Reuse a clear mixture-strategy column and keep constant-budget details next to the chart if converting the table to a redesigned plot, which would still not be an original-figure reproduction.

## T12 — COCO subgroup captioning evaluation (p44)

The compact table reports subgroup mean differences, p-values and overall CIDEr. It uses CIDEr on roughly a 0–1 scale, unlike the 0–100-style main reporting; 1.138 corresponds to 113.8 in the main table. The paper uses two-sided unequal-variance per-sample tests on one model, whereas cited prior work uses multiple trained models. Non-significance does not establish equality. The displayed 1.128−1.152 is −.024 from rounded cells while the reported difference is −.025, which may reflect hidden precision and should not be overwritten. Reuse explicit subtraction direction, scale and test unit; do not synthesize confidence intervals from p-values alone.

## T13 — Model card (pp45–47)

One continuous three-page table covers March 2022 model details, intended scope, factors, metrics, data, uncertainty, analyses and limitations. Category-spanning headers and a wider answer column allow long-form documentation without turning it into decorative cards. Preserve the single-model uncertainty limitation, English training scope, 18-benchmark inventory and lack of intersectional-bias evaluation. The table is a documented source artifact, not evidence that each listed aspiration was experimentally validated. Reuse consistent continued-table headers and keep section headings with their following rows; the original leaves Metrics at the end of p45, an avoidable orphan in a redesign. Count all three pages once.

## T14 — M3W datasheet (pp47–49)

This continuous table documents 43.3M webpages/185M images/182GB text, byte/image-position representation, redundancy, collection, filtering, splits and non-distribution. The instance unit is a webpage, not an image-text pair. Preserve that unit and the stated 2021 collection period; do not add M3W images to pair datasets as though the training instances were interchangeable. Reuse a question/answer table with category bands for provenance and availability. Three pages are one table-reading item.

## T15 — LTIP datasheet (pp50–51)

The two-page table describes 312M image-text instances, selected websites, possible duplicate samples, date/location cleanup, English predominance and unavailable preprocessing/distribution. Its matching schema enables comparison with M3W and VTP while preserving distinct representation details. Reuse parallel fields and explicit unknown/not-applicable answers rather than leaving blanks that look like omissions. Do not translate “no labels” into “no textual supervision”: the captions supply the training signal. Count the continuation once.

## T16 — VTP datasheet (pp52–53)

The same schema documents 27M video-text pairs, compressed video rather than still images, collection/preprocessing and non-distribution. Preserve video count separately from frame count and the approximate 22-second mean duration stated in the method. Reuse aligned provenance fields to make modality-specific differences visible; don't duplicate all narrative into a main method diagram. This is one two-page table, and Appendix G following its caption belongs to visual credits rather than a seventeenth table.

## UL1 — Before/after-image alignment example (p27)

The compact two-row dog/cat text example contrasts text preceding its relevant image with text following it. Its aligned columns make the ambiguity in webpage serialization visible without photos. Preserve the order of tags and sentences; the example motivates stochastic previous/next-image alignment at training, not a changed inference causal rule. Reuse paired minimal sequences when the core issue is ordering. It is one unnumbered explanatory listing, not two figures or two papers.

## UL2 — Dialogue conditioning prompt (p32)

The monospaced transcript contains a role introduction and three image-conditioned examples (cat, dinner, graph), including a follow-up question. It reveals the hidden conditioning behind F1/F11's dialogues. Preserve roles, sample order and the fact that the PDF supplies image placeholders in this prompt listing rather than the actual three prompt images. Reuse a readable prompt block adjacent to a qualitative figure's protocol note. Do not claim the qualitative dialogues are unprompted or that these sample utterances are fresh benchmark predictions.

## Reusable design and validation rules

1. Use freeze/train symbols redundantly with color; check every module's state separately for pretraining, few-shot inference and task fine-tuning.
2. Show the unique bridge operation: variable-to-fixed token resampling, Q/K/V provenance, zero-initialized gated residuals, and image-causal masking. Generic model rectangles alone omit the contribution.
3. Record prompt length, support pool, shots/class, text-only demonstrations, decoding and actual cap. Budget labels must match the executed protocol.
4. Bind normalization and aggregate calculations to source cells. Keep missing results, compute-normalized timing, model components and task metrics distinct. Source contradictions are documented, not silently repaired.
5. Maintain a stable visual language across qualitative successes and failures: gray input, pink output, exact original language, visible temporal order and selected-example labels.
6. Long tables and transcript figures need native readable text and deliberate page/column sizing. PDF font identities and sizes are in font_identity.json; captions stay separate from figure artwork. All whole-figure, final-freeze and independent-review gates remain separate from this reading completion.
