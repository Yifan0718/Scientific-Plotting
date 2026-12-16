Reconstruction of the complete original Figure 3, including both panels and all eight model points in each. All coordinates are recovered from four PDF vector polylines and calibrated against the original axis grids. The source y values differ from Table 3 for some DenseNet models; the figure version is preserved and the table values are retained separately in data.json. Parameter counts are expressed in millions and FLOPs in billions. The 55% anchor is computed from the matched DenseNet-201/ResNet-101 coordinates; it does not assert higher accuracy or exact equality of errors. The caption states the supported advantage directly. Grayscale uses redundant filled-circle/open-triangle identity.

## Restored source scope and contribution

The comparison reuses the public ResNet Torch implementation with matched preprocessing and optimization settings. ImageNet uses batch 256 and 90 epochs with learning-rate drops at 30 and 60, except DenseNet-161: batch 128, 100 epochs and an additional drop after 90. The authors conclude that a DenseNet with ResNet-50-like compute performs on par with ResNet-101, which uses about twice as much compute. The approximate source claim and original figure coordinates are both retained.

## Source detail to preserve

Figure 3, pp. 6–7: preserve the authors’ comparison on both parameters and computation at the time of publication.

## Source detail to preserve

PDF p. 7: the shared settings were tuned for ResNets. Retain the authors’ stated possibility of further improvement.

## Source detail to preserve

PDF p. 7, section 4.4: keep the authors’ equality and twofold computation claim, with attribution; retain all digitized coordinates.
