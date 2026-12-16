# Q29: controlled calibration comparison

Scientific question: how post-hoc probability correction changes confidence reliability for one CIFAR-100 ResNet-110 with stochastic depth. The complete original Figure 4 contains four treatment panels and is counted once.

Read scope: all ten main-paper pages and all four official supplement pages, with all eight figures and four tables inspected; see the shared P131 analysis record. Definitions are in §2, calibration procedures in §4, dataset/evaluation conditions and Figure 4 in §5. Temperature scaling minimizes validation NLL and preserves class predictions. Binning can change the predicted class; no accuracy-improvement claim follows solely from smaller calibration gaps.

Data mapping: 40 accuracy rectangles, 40 gap rectangles, four ECE labels and the shared identity line. The ECE labels cross-check main Table 1. Source diagram geometry has ten bins, while ECE uses fifteen bins. Gap endpoints are recovered separately rather than assuming they equal bin midpoints. Zero-height rectangles are retained as source geometry and are not interpreted as known sample counts. No error bars, sample frequencies or recalculated ECE are invented.

Recovery: exact vector coordinates from pinned PDF page 8, using the source axis rectangle and each panel's first/last bar boundaries. Extraction stores all selected original commands, the tick calibration and printed word spans. Numeric precision is that of the published graphic, not raw training logs. Figure 1 was considered but not selected because its upper accuracy lines do not exactly complement its lower error annotations and the caption does not identify a common row split.

Layout: preserve the compact four-panel row. Small local labels and identical axes reveal calibration differences. Blue bars identify empirical accuracy; a hatched gap layer remains visible in grayscale. All mathematical symbols and captions are TeX; the numeric plot remains precise without simulated hand-drawn roughness.

## Source detail to preserve

PDF p. 8, Figure 4: among the three methods, temperature scaling most closely recovers the diagonal. The same ECE values can be checked in Table 1 on p. 6.
