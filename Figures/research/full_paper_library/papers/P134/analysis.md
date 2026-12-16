# P134 — Adam: A Method for Stochastic Optimization

## Scope

Diederik P. Kingma and Jimmy Lei Ba, Adam: A Method for Stochastic Optimization. The source is arXiv1412.6980v9, dated30January2017, carrying the ICLR2015 conference designation. All15pages were read, including the four-page convergence appendix and complete references. All four figures and both algorithms were actually displayed. Figure2 contains three axes grouped as(a)and(b); Figure4 contains twelve small multiples, not just two simple plots. There is no numbered table in this fixed PDF.

## Algorithm and assumptions

Adam maintains exponentially decaying estimates of the first gradient moment m and second raw moment v. Both begin at zero. Dividing by1-beta1^t and1-beta2^t corrects the initialization factors under the stationarity calculation, and the update divides corrected m by the square root of corrected v plus epsilon. The second raw moment is not the centered variance; calling it a variance estimate without that distinction would alter the method. The stated tested defaults are alpha0.001,beta1=0.9,beta2=0.999,epsilon1e-8. All operations are elementwise.

The text interprets m/sqrt(v) as a signal-to-noise-like ratio and explains diagonal gradient rescaling when epsilon is neglected. The bias-correction derivation explicitly has a residual zeta for changing second moments; it does not show an unbiased estimate of an arbitrary nonstationary current distribution. Section3 occasionally calls beta2 itself small while describing slow decay, whereas the algorithm and Section6.4 make clear that beta2 close to1 produces slow averaging. Reconstruction prose uses the explicit recurrence, not that ambiguous wording.

The online-convex analysis assumes bounded gradients and parameter distances, alpha_t proportional to t^-1/2, and a decaying beta1,t. It is not a theorem about the fixed-step nonconvex network experiments. The AdaGrad correspondence also depends on bias correction, beta1=0, beta2 approaching1 and the annealed step size. RMSProp with momentum instead applies momentum after rescaling; it is not generally the same update ordering as Adam.

AdaMax uses an exponentially weighted infinity-norm accumulator u_t=max(beta2 u_(t-1),abs(g_t)). It retains first-moment bias correction but needs no analogous correction of the max accumulator. The separate temporal-averaging extension averages parameter iterates and has its own initialization correction. It should not be confused with averaging gradients inside Adam.

## Experiments and interpretation

The optimizer comparisons share initialization and select best settings from dense hyperparameter grids. Logistic regression uses MNIST784-dimensional inputs or IMDB10000-word sparse bag-of-words features, batch128 and alpha/sqrt(t). IMDB dropout acts on input features. Fully connected MNIST networks have two1000-unit ReLU hidden layers; deterministic objectives permit a comparison with SFO, whereas stochastic dropout violates SFO's fixed-subfunction premise. The two SFO panels compare objective decrease against epochs and normalized wall time separately.

The CIFAR-10 CNN has three5x5convolution stages(c64,c64,c128),3x3max pooling with stride2 and a1000-unit ReLU layer. Input whitening and optional dropout at input/fully connected layers are specified. Figure3 has six optimizer/regularization conditions. Its left panel magnifies the first3epochs on linear cost axes; the right covers45epochs with a logarithmic cost axis. Adam and AdaGrad initially make fast progress, but the non-dropout Adam and Nesterov-SGD curves later reach substantially lower training cost than AdaGrad. These are training objectives, not test accuracy, and dropout changes the objective. The text reports only a marginal Adam improvement over momentum SGD for this CNN.

The bias-correction ablation trains a VAE with one500-unit softplus hidden layer and50Gaussian latent dimensions. It crosses beta1 in{0,0.9}, beta2 in{0.99,0.999,0.9999}, step sizes across log10alpha -5to-1 and checkpoints10/100epochs. Large-beta2 runs without correction are less stable for some learning rates. The12-panel layout separates these factors; its clipped high-loss regions are not numeric infinity measurements.

## Direct checks on the mathematical appendix

The appendix was read rather than skipped as nonvisual material. A concrete problem in the printed Lemma10.3 prevents treating the displayed proof as a verified general guarantee: for T=1,g=0.1 and the valid bound G_infinity=0.1, the stated left side is0.1 but its right side is2*0.1*0.1=0.02. Thus that lemma as printed fails under its stated bounded-gradient assumptions. Lemma10.4's displayed statement and its final proved expression also have different prefactors, and the final page changes a denominator from(1-beta1)to beta1 relative to the main theorem. These are observations of this fixed version, not a claim that the empirical curves are fabricated. The reproduction uses measured graphical evidence and makes no convergence guarantee from the appendix.

## Reproduction and visual lessons

Q32 reproduces all of Figure3: six series in each of the early/long-run panels, distinct horizons, original y-scale types, titles, axes and condition identities. It uses exact PDF vector vertices and calibrated ticks, not digitized screenshots or newly trained toy curves. The source draws some path continuation outside each clipping box; the reconstruction uses the same visible viewport. Changing a linear axis to log or combining the two time windows would lose the original argument about early versus later behavior.

A common method color paired with distinct dropout styling improves traceability, while the full condition key remains explicit. Direct captions distinguish training cost from generalization and optimizer effects from stochastic-regularization conditions. Densely arranged small multiples are justified when they isolate a full factorial ablation, as Figure4 does; one cherry-picked panel would not represent that figure.

## Every figure and table

### Figure 1 — main, PDF page 6

Two logistic-regression panels compare dense MNIST and sparse IMDB features. MNIST has three curves; IMDB has four dropout curves. The first uses45epochs while the second has a much longer horizon. NesterovSGD and Adam are close on MNIST; Adam/Adagrad are close on sparse IMDB and NesterovSGD remains higher. Cost is negative log likelihood; no test-error ranking is shown.

### Figure 2 — main, PDF page 7

Panel(a)shows five optimizers on a dropout-regularized MNIST MLP with a logarithmic training-cost axis. Panel(b)contains two additional axes comparing SFO and Adam on a deterministic MLP: iterations and normalized wall time. Those two resource axes support different parts of the speed claim. The whole figure has three plots, and a reproduction must keep the deterministic/stochastic conditions distinct.

### Figure 3 — main, PDF page 7

Six CIFAR-10CNN training-cost series appear in both panels. The left first-three-epoch window uses a linear0.5–3.0scale; the right45-epoch window spans many orders of magnitude. Early Adagrad progress does not predict its later plateau; Adam and Nesterov without dropout finish lower. Dropout conditions retain higher stochastic training costs and cannot be relabeled as worse test performance. This complete figure isQ32.

### Figure 4 — main, PDF page 8

Twelve small multiples combine two checkpoints, two beta1values and three beta2values. Red bias-corrected and green uncorrected curves sweep log10learning rate. Each panel preserves the same loss/step-size framing; some high-loss values are clipped at the top. The pattern supports correction particularly for beta2near1, with effects depending on checkpoint and step size. All factor labels and12panels were inspected in the enlarged complete crop.

### Algorithm 1 — main, PDF page 2

Adam initializes m,v atzero, computes gradient, updates biased moving averages, explicitly corrects both initialization factors and applies the normalized first-moment update. The denominator contains sqrt(vhat)+epsilon. Operations are elementwise, and beta^tmeans exponentiation. Default settings are empirical tested defaults, not a universal hyperparameter prescription.

### Algorithm 2 — main, PDF page 9

AdaMax replaces the second-moment recurrence by max(beta2*u,abs(g)), with first-moment correction retained. It is derived from an Lpweighted history limit. The max accumulator does not need the same initialization correction as v. The algorithm’s different alpha default0.002 is stated separately.
