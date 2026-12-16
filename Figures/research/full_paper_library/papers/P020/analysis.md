# P020 — MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework

## Contribution and reading scope

MetaGPT makes software-development roles communicate through structured intermediate artifacts and a publish–subscribe message pool, then lets engineers use execution feedback to revise generated code. The contribution is a workflow and interface design: Product Manager → Architect → Project Manager → Engineer → QA, with PRD, design, task, code, and test artifacts connecting them. It is not a newly trained foundation model, a proof that role specialization guarantees correctness, or the meta-learning meaning of “learning to learn.” A strong reproduction should make artifact dependencies, selective subscription, and the execution/debug loop visible before decorating the agents.

Read all 29 pages of the fixed arXiv v7 source, including references and Appendices A–E. Visually inspected every scientific figure/table and six continuous boxed listings, on pages 2, 4, 5, 7–9, and 16–29; enlarged F11/F12 and rotated T9 for legibility. Inventory: 12 numbered figures, 9 numbered tables, 6 unnumbered listings = 27 items.

Primary PDF SHA256: `17582e47647fac8eaa3681feade41c8408310c4133acc5c6823565fbe880e1ac` (arXiv:2308.00352v7, 2024-11-01). The official ICLR PDF is also 29 pages, SHA256 `76d733b2c9e04ea0ade6c845c55b52bb784c894358f872e63733aaa65fb69b39`. Its title-page author/running-header and some main-text references differ. Appendix pages 15–29 have identical text after running-header removal and identical rendered scientific page bodies below the header. The proceedings lists a single Paper; its complete formal written appendices are covered by the read primary document.

Sources: [fixed arXiv version](https://arxiv.org/abs/2308.00352v7); [official ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6507b115562bb0a305f1958ccc87355a-Abstract-Conference.html); [official PDF](https://proceedings.iclr.cc/paper_files/paper/2024/file/6507b115562bb0a305f1958ccc87355a-Paper-Conference.pdf). Page numbers below are PDF pages, not screenshot filenames or separate source versions.

## Full-paper interpretation

Sections 1–3 motivate structured software teamwork, contrast free conversation with SOP-governed artifacts, and define role specialization, communication, and executable feedback. Agents publish structured messages to a shared pool and subscribe according to role; they act when prerequisites are satisfied. The engineer compares errors and prior artifacts through memory and retries, with the stated retry limit. “Single attempt” in the Pass@1 caption does not mean one model invocation: one candidate may contain several internal feedback steps.

Section 4 uses HumanEval (164 tasks), MBPP (427 tasks), and SoftwareDev (70 tasks). The main SoftwareDev comparison selects seven tasks; the role ablation uses two; the backend/prompt studies select five. Pass@1, completion, human executability on a 1–4 ordinal scale, and human revisions are separate outcomes. “Productivity” is tokens divided by code lines, so lower is better. Lines of generated code are output size, not independent proof of functional quality. The cited GPT-4 baseline in F4 and the newly tested GPT-4-0613 conditions in T7 use different prompting/parsing protocols and cannot silently substitute for each other.

Appendix A discusses contextual specialization, self-improvement and AgentStore; these are outlook/interface claims, not the experiments' measured capabilities. Appendix B presents a development example but its user input, PRD, architecture, tasks, code and screenshot do not maintain one consistent product contract. Appendix C gives task prompts, backend/instruction experiments, and baseline sensitivity. Appendix D states missing specialized UI/front-end roles and multimodal tools and difficulty controlling checkpoints/interrupts, then ethics/privacy discussion. Appendix E explains context use, hallucination reduction, and message overload. Local framework operation does not establish that third-party LLM calls remain local.

## F1 — Human SOP and agent workflow (p2)

The left staircase maps planning through testing to conventional software development; the middle vertical role/artifact chain maps the same idea to MetaGPT; the narrow right column shows initial requirement and final acceptance. This side-by-side semantic correspondence is the main strength. Saturated blue headers, pale boxes and numbered stages establish hierarchy; document/code icons identify outputs, while avatars identify roles. Preserve the five roles, requirement-to-acceptance direction, and artifact handoffs. A reusable adaptation should replace tiny avatar decoration with concise role labels and explicit artifacts, retain the contribution in a short title, and keep the explanatory caption outside the artwork. The diagonal “Human Developing SOP” is supporting orientation, not another algorithmic edge.

## F2 — Message pool and execution feedback (p4)

A shared-pool diagram at left is connected by a zoom link to an engineer's profile, memory, code, historical artifacts, execution and debugging loop at right. Explicit fields in a sample message make the communication protocol more concrete than generic speech bubbles. Subscription and publish are separate operations, and the tools legend distinguishes web search, debugging and diagrams. Preserve selective delivery and the error-driven return path; do not draw every role as exchanging every message with every other role. The dense small code/history content needs a larger detail panel at final publication size; the profile header and common lavender container help grouping, but nested borders should not dominate the loop. Reuse the overview-to-local-mechanism composition for any multi-agent method whose key novelty is shared state plus selective action.

## F3 — Worked 2048 development process (p5)

The figure populates five role panels with actual PRD, design, task list, code and test outputs, linking a human request to an interactive game. It supplies concrete evidence for the abstract F1/F2 mechanisms. Its useful design feature is consistent action labels such as WritePRD/WriteDesign/WriteTasks/WriteCode; the text artifacts carry the science. The two-column serpentine reading order and small “Anything Unclear?” connectors are harder to follow than a simple top-down chain. A reproduction must retain every role and output rather than cropping only a convenient panel; use explicit step numbers and separate full-size artifact excerpts from the overview. A thumbnail of a program is a qualitative outcome, not a benchmark success rate.

## F4 — HumanEval and MBPP Pass@1 (p7)

Paired cyan/lavender bars compare two benchmarks across models; direct labels communicate percentages and a red dotted enclosure singles out the two MetaGPT variants. Missing benchmark entries are shown as dashes, not zero-height measured results. Main values are 81.7/82.3 without feedback and 85.9/87.7 with feedback, increases of 4.2/5.4 percentage points. Preserve benchmark identity, original model labels, missingness and baseline comparison protocol. The source omits a numeric y-axis and relies on direct labels; a faithful reconstruction can preserve the original geometry while documenting the scale, and an explicitly labeled redesign can add a conventional zero-based percentage axis. Do not invent standard errors or turn a historical comparison into a current leaderboard. The rotated model labels need adequate bottom margin; the caption remains outside the plot.

## F5 — Gallery of developed software (p8)

A mosaic of real windows demonstrates breadth, including games, graphics, tabular tools and utilities. The screenshots' recognizable canvases, controls and output states make the diversity visible without prose. It is a qualitative gallery: unequal thumbnail sizes and no task IDs prevent extracting per-task performance or treating it as the 70-task denominator. Reuse category-grouped screenshots with aligned frames and explicit task IDs, preserving legible representative output regions instead of enlarging decorative operating-system chrome. Keep the source gallery as one figure; individual thumbnails are not separate reproductions.

## F6 — AgentStore interface (p16)

The screenshot shows conversations, agent cards, categories and search, supporting the appendix's description of agent discovery and management. Repeated cards and consistent profile tiles give a clear interface hierarchy. Much text is tiny at paper scale, so the useful scientific signal is the organization of the interface rather than exact microcopy. Reuse a cropped, annotated interface view when the interface itself is the result, with a caption stating its status. The screenshot does not demonstrate an experimentally evaluated agent economy or all described self-improvement capabilities.

## F7 — Generated competitive quadrant (p18)

The generated chart places drawing products on qualitative reach/engagement axes and names actions in four quadrants. Spatial grouping gives an immediate planning artifact, but the source contains label collisions around Our Target Product/GIMP and Paint.NET. There are no calibrated measurements or uncertainty intervals, so positions are qualitative placements rather than empirical market data. Retain the drawing-product labels and quadrant meanings; a redesign may move labels with leaders to preserve point positions. Its drawing-app content also conflicts with the adjacent color-meter PRD, which must be disclosed in a worked workflow example.

## F8 — Generated class/interface diagram (p19)

Two UML-style boxes show ColorPicker.get_rgb_at(x,y) and GUI methods with a “uses” relationship. Attributes/method compartments and a uniform pale fill make a small generated interface readable. The stated Drawing App caption does not match the displayed screen-color-reading interface. Preserve that provenance distinction; do not relabel it as a fully implemented drawing architecture. Reuse method signatures as the useful content, keep association labels off lines, and check that the named methods exist in subsequent code. The later displayed ColorPicker instead uses select_color/get_color, so the interface contract is not satisfied by that code excerpt.

## F9 — Generated call sequence (p20)

Three lifelines—main, ColorPicker and GUI—show instantiation, a user mouse event, RGB retrieval, return, and GUI label update. The yellow event note, solid call arrows, dotted return and self-loop differentiate interaction types. Preserve arrow endpoints and temporal order, including the source's GUI-to-main start() arrow; do not silently reverse it without labeling a corrected design. This is a color-meter sequence despite the Drawing App caption. Reuse the event→request→return→display pattern with enough horizontal space for signatures; the manuscript's p19 reference to F12 is inconsistent with this drawing-example sequence, which is F9.

## F10 — Drawing application output (p23)

The screenshot combines a blank drawing canvas, Save/Open, tool buttons and a color chooser. It grounds the pipeline in a recognizable delivered artifact and provides readable controls at this scale. It shows a drawing application, not the PRD's real-time screen RGB meter, and a screenshot alone does not establish every tool's functionality. Reuse screenshots that expose the required interaction and completed output state, with concise annotations only where needed. Preserve both the app and the color chooser as one result figure.

## F11 — Recommendation-engine class design (p26)

Twelve UML-style classes combine users/content, profiles and feedback, collaborative/content filtering, a central Recommender, and experimentation/optimization/monitoring/privacy/advertising. Enlarged inspection verified class fields, method signatures, association multiplicities and curved links. Grouped compartments and a central integration class make the dependency structure legible, but long signatures and edges crossing the page require close zoom; the source explicitly asks readers to zoom. A reproduction must retain the full topology and all classes, rather than keeping only the central Recommender. A practical redesign can separate data/model/service groups, shorten displayed types with a glossary, and give signatures more width. Note that the ContentBasedFiltering Model constructor repeats Recommender-like arguments, while F12 calls fit/predict methods not fully listed here: generated interface artifacts require contract checks, not automatic correctness claims.

## F12 — Recommendation-engine call flow (p27)

Eleven lifelines connect user/profile creation, model fitting, experimentation, predictions, feedback, refitting, optimization, reporting and privacy calls. The top/bottom repeated participants help trace long lifelines, and left-to-right order places the recommender near both models. Enlarged inspection covered every message and endpoint. Its horizontal density is high: at publication width, the long model names and call labels become small. Reuse this as a full-width or landscape sequence diagram, or explicitly redesign it into named phases while preserving complete ordering. Do not drop Privacy/Advertising as “decorative” nodes; they are present in the original. The method-call inventory should be checked against F11's declared interfaces. This whole diagram counts once.

## T1 — SoftwareDev summary statistics (p8)

Three columns compare ChatDev, MetaGPT without feedback and MetaGPT with feedback across executability, time, tokens, code size, productivity and revisions. A blue header, zebra rows and bold per-row best values make unlike metrics scan quickly. Preserve metric units and direction: productivity is tokens/line, and execution is a human 1–4 score. The no-feedback variant takes 503 seconds; the feedback variant takes 541 seconds and scores 3.75. The adjacent prose combines 503 with 3.75, so plot data must come from the correctly labeled table cells. Feedback uses 31,255 tokens versus 24,613 without it; lower revision cost is accompanied by extra calls. Reuse grouped row labels, explicit up/down directions and careful variant names. This table is a reading item, not an original-figure reproduction.

## T2 — Framework capabilities (p9)

A seven-row capability matrix contrasts five frameworks using green checks and orange crosses. The left capability column and uniform cell alignment support rapid comparison; icons redundantly distinguish binary state beyond color. Preserve the paper's historical scope and definitions. “Code generation” appears for every framework, while PRD/design/API interface/precompilation differentiate the displayed MetaGPT column. These are author-assigned capability categories rather than a measured accuracy table or a claim about current versions. Reuse such a matrix only with a dated version/protocol note and a clear definition for each check.

## T3 — Role ablation (p9)

Role-presence columns followed by agent count, code lines, expense, revisions and executability make each configuration explicit. The two three-agent settings differ—Architect versus Project Manager—so the design permits comparing composition as well as count. Preserve all five rows, the two-task scope and the absence of QA from this particular ablation. Four roles score 4.0 with 2.5 revisions and $1.385 expense; the cheapest engineer-only row is not the best functional row. Bold marks are metric-specific; no monotonic causal claim about “more agents always better” follows from this small ablation. Reuse a configuration matrix beside results instead of encoding agent count as though compositions were interchangeable.

## T4 — Executability by task (p24)

Seven named tasks expose the distribution hidden by an average: MetaGPT scores 3 then six 4s; ChatDev scores 2,2,1,3,1,4,2; other shown methods score 1. A separated average row and explicit 1–4 rubric help interpret the score. The rounded means 3.9/2.1 are not the 3.75/2.25 values from T1; keep the reported experimental/table contexts separate. Reuse paired per-task results with the rubric visible, and avoid labeling these ordinal human scores as success percentages. The first seven tasks in T8 identify this comparison set.

## T5 — Backend comparison (p24)

Rows compare GPT-3.5, GPT-4 and Deepseek Coder 33B on a five-task subset. The Open source flag is a categorical property; time, lines, executability and revisions are measured outputs with different directions. GPT-4 scores 3.8 versus 2.8/1.4 but takes 552.94 seconds versus 75.18/1186.20. Preserve exact model/version context and do not infer a hardware-controlled throughput result from these times. Reuse the simple compact row layout, separate the categorical flag from quantitative columns, and avoid extra precision unsupported by the experimental repetition details.

## T6 — Instruction detail (p24)

Two rows compare high-level and detailed prompts with word count, cost, code size, executability, productivity and revisions. The prompts immediately above the table explain the intervention. Detailed instructions raise score 3.8→4.0 and lines 178.2→257, but revisions 1.2→1.6; the table does not show uniform improvement. Keep the five-task scope and productivity definition. The displayed productivity is not identical to dividing the displayed mean tokens by mean lines; aggregation may differ, so do not overwrite it with a computed ratio without underlying data. Reuse a paired protocol description adjacent to the results, maintaining separate means and ratios.

## T7 — Prompt/parser sensitivity of GPT baselines (p25)

Six rows provide five runs plus mean and standard deviation for three settings and two dated models. Showing individual runs makes the uncertainty interpretable. A is a direct HumanEval request, B adds code parsing, C adds a code-only system prompt. GPT-4-0613 means are .724/.812/.800, demonstrating substantial protocol dependence; GPT-3.5 means are .357/.346/.577. Standard deviation across five runs is not a confidence interval. Preserve settings and dated model names, and use this table to require matched prompt/parser/version when comparing F4's cited baseline. Reuse individual observations plus mean/SD without inventing significance tests.

## T8 — SoftwareDev prompts (p28)

Eleven task IDs, names and full prompts are set in a long-form three-column table; a horizontal rule after ID6 separates the main seven-task subset. Variable row heights preserve instructions rather than forcing tiny text into equal cards. The first short game requests and later detailed application requests have visibly different specificity. Preserve original English prompt wording and task IDs when deriving a reproduction protocol. Reuse hanging multiline rows and explicit subset separators; do not claim that these eleven examples constitute the full 70-task release or normalize the prompts into a different task.

## T9 — Additional no-feedback results (p29)

A landscape table groups code, document, cost, revision and executability statistics. It was inspected after rotation; all eleven visible IDs 0–10 and the average row were covered. The caption says ten selected tasks, whereas eleven rows are shown, and the last row is labeled the average of 70 tasks—not the mean of the visible sample. Preserve that discrepancy and the no-feedback/GPT-4-32K context. Revisions .51 exclude score-1 items, a different denominator from all tasks. ID5 reports 294 document lines and 3 files but 96 lines/file; arithmetic gives 98, so keep the source value with an explicit note rather than silently correcting it. The grouped headers are useful, but wrapped error notes and many columns make a two-level landscape layout preferable. A redesign should retain the raw eleven rows separately from the reported full-set average.

## UL1 — User input (p17)

The blue-titled one-line listing asks for a Python GUI drawing app. Strong containment makes it a clear pipeline input, and line numbering matches later artifact boxes. Preserve this exact requested product when tracing requirements. Do not replace it with the color-meter requirement simply to make later artifacts look coherent. Reuse a short input card only when it contains the actual scientific example; it is not a standalone method figure.

## UL2 — Product Requirement Document (pp17–18)

One continuous two-page listing includes goals, stories, competitor analysis, requirement pool and UI draft for a real-time screen color meter. It is analyzed once despite the page break and repeated title. Field headings and code-style nesting expose the intended structured contract, while tiny monospaced type and pale green/magenta syntax are difficult at paper scale. The content conflicts with UL1 and F7's drawing products. Reuse field-preserving excerpts with an explicit continuation marker and machine-checkable requirement IDs; check the product identity before passing the artifact to the next role.

## UL3 — System design (p19)

The listing specifies Tkinter/Pillow screen-pixel extraction, real-time RGB labels, tests and files main.py/color_picker.py/gui.py/tests.py. Its file list and implementation approach are concrete interfaces useful to downstream agents. Preserve these details when comparing to F8/F9 and later code. The source's “requirements are clear” statement is an agent output, not proof that the preceding drawing/color-meter contradiction was resolved. Reuse a compact design contract that links each requirement to a file/interface, with readable monospaced text and enough line wrapping.

## UL4 — Task allocation (pp20–21)

The continuous Tasks listing specifies packages and file responsibilities, then a task list and shared knowledge. The second page is mistakenly headed Product Requirement Document; its content continues task allocation. Count it once, preserve the original heading discrepancy, and do not create a second PRD item. Its main/canvas/tools/color_picker/file_manager files describe a drawing app and differ from UL3. Reuse explicit file ownership and dependencies, but validate the file set across design/task/code stages before claiming an end-to-end consistent SOP example.

## UL5 — Generated color_picker.py (p22)

The code creates a Tkinter Color button, opens colorchooser.askcolor(), stores the selected color and exposes get_color(). Syntax color and line numbers distinguish code from prose. The displayed interface supports a drawing color selector; it does not implement F8's get_rgb_at or the PRD's live screen sampling. Preserve code exactly when documenting the source, and label a corrected implementation as a correction. Reuse short complete functions with a clear filename; avoid shrinking entire modules to illegible screenshots.

## UL6 — Generated unit tests (p22)

The test listing creates a Tk root and ColorPicker, checks default black, assigns white and checks retrieval, then destroys the root. Its correspondence with UL5 is useful, but the ColorPicker import is commented out, and the tests do not exercise the dialog or real-time screen sampling. Code appearance cannot establish executability or requirement coverage. Reuse tests that check the actual acceptance behavior and resolve imports before describing them as runnable. This paper example was read as source content; its code was not executed as an instruction.

## Reusable workflow rules and reproduction boundaries

1. Identify the contribution through actual artifacts and operations: shared pool, filtered subscriptions, prerequisite checks and execution feedback. Generic avatar cards cannot replace those semantics.
2. Bind each result to variant, dataset subset, denominator, prompt/parser/model version and uncertainty definition. Capture raw source cells before redesigning their layout.
3. Check the user request, PRD, class signatures, sequence calls, file list, code and tests as one contract. The appendix's mismatch supplies a concrete counterexample to purely visual consistency checks.
4. Keep qualitative screenshots/quadrants separate from measured accuracy, timing and human scores. Preserve unknown coordinates/uncertainty as unknown.
5. Use typography appropriate to content: serif explanatory text, readable sans labels in diagrams, and real monospaced code. Exact PDF font identities/sizes are recorded separately in font_identity.json; screenshots need not share the manuscript's font family. Captions remain manuscript text rather than flattened into figure bodies.
6. Reproduce each whole original figure as one unit. Its panels, screenshots, font variants and redrawn tables do not increase the whole-figure reproduction total. This reading record makes no final-freeze, native-Windows or independent-review claim.
