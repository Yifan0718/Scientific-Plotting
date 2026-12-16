# Scientific brief

This is complete Figure 1 with eight source curves: two MNIST test-accuracy trajectories plus three percentile curves in each of two conditions. Every vector segment is retained. Accuracy uses original numeric tick calibration; its visible curves begin and end where the source draws them, even though the experiment is described as 50000 steps. No curves are extended to guessed initial/final values.

The two activation panels have no numeric x tick labels. Their horizontal coordinate is normalized displayed progress, not an invented per-step training log. Their y axes use all three original -2,0,+2 tick positions. These are15/50/85th percentiles of the inputs to one typical sigmoid, not uncertainty over seeds or confidence intervals. Their line styles are explicitly keyed for grayscale reading. The original compact three-panel arrangement and common activation y range remain.

## Restored source scope and contribution

The original Figure 1 attributes faster training, higher test accuracy and reduced internal covariate shift to BN in this MNIST experiment. The distribution is still identified as the 15th, 50th and 85th percentiles of one typical sigmoid input.
