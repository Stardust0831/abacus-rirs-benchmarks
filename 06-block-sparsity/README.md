# Can atom blocks reduce the memory footprint?

**Keep the dense metrics for now.** Distance screening exposes substantial sparsity at 500 atoms, but cutting the metrics can destroy positive definiteness. Restricting only the coefficients preserves the variational problem and still leaves the dominant memory costs. The measurements used an instrumented ABACUS build based on `81142791`, with distorted Γ-point BaTiO₃ cells from the [40-atom](../01-bto40-grid-accuracy) and [scaling](../03-bto-scale-135-320-500) suites.

## What was measured

Block the sample and auxiliary axes by atom of origin. Count all ordered pairs including the diagonal. Retain an entire block when the minimum-image distance between the two atoms is at most R bohr. The [screening table](screening.csv) reports retained scalar entries and the discarded Frobenius norm relative to the full matrix. The norm-only sweep is separate.

At 15 bohr the 500-atom cell retains 79,918 of 250,000 blocks. The retained fractions for the squared Gram matrix G, unwhitened integral Y, auxiliary metric V, symmetric inverse square root W and coefficients C are 31.34%, 31.30%, 31.24%, 31.24% and 31.30%. The discarded relative norms span 0.000128 for G to **0.384 for C**. The eight-GPU SCF converged and saved its state. A subsequent full-spectrum replay ran out of workspace. Sixteen GPUs completed that replay.

## Accuracy gates

With A the sampled density matrix and G its elementwise square, use the original regularization and restrict C to a fixed set S of atom pairs. The projected stationary equation is

```math
Q=G+10^{-8}\operatorname{diag}\left(\max(A_{ii},10^{-15})^2\right),\qquad
P_S(Q C V)=P_S(Y),\qquad C=P_S(C).
```

Rebuild S from the geometry, solve this equation and its adjoint on the same support, then evaluate exchange with the unregularized G. Compare at fixed density to the full solve. Require positive curvature, both relative projected residuals at most 1e−8, absolute energy change below 0.1 mHa/atom and maximum Cartesian force change below 0.0005 eV/Å. [Acceptance data](acceptance.csv) include rejected and unfinished variants. Letters identify restricted matrices. Bclip clips after solving and Bdomain uses local two-stage solves. Empty physical fields indicate unavailable results.

* At 135 atoms and 15 bohr, hard truncation gives minimum eigenvalues −3.74e−7 for Q and −159.63 for V in their respective matrix units. Even an accurate linear solve would not certify a minimum.
* With full Q and V, 18 bohr is the smallest tested common pass for 40 and 135 atoms. It keeps 100% and 99.32% of C respectively. At 135 atoms the maximum force change is 1.37e−7 eV/Å. At 15 bohr the adjoint did not finish. Neither 320 nor 500 atoms has a corresponding physical accuracy test.

## Capacity estimates

The nominal budget is 120 GiB host and 8 × 16 GiB GPU memory. Numbers below are **modelled** peaks in GiB, including the reverse pass and grid allowance. Use `back_grid` at R = 15 in [capacity.csv](capacity.csv). The full truncation scenario is a cost comparison only.

| Atoms | Model | Host | GPUs combined | Largest GPU |
|---:|---|---:|---:|---:|
| 500 | Dense | 69.71 | 94.04 | 12.03 |
| 500 | All truncated (`sparse`) | 66.20 | 68.88 | 8.67 |
| 500 | Projected C, full Q and V (`exact`) | 98.37 | 101.05 | 12.71 |
| 1,000 | Projected C | 341.90 | 295.72 | 36.97 |
| 2,000 | Projected C | 1,264.52 | 965.94 | 120.75 |

An earlier dense 500-atom run [sampled](sampled.csv) 113.52 GiB host RSS, 119.32 GiB combined GPU memory and 15.03 GiB on the busiest card. Each row records one card and repeats the run-level peaks. Divide bytes by 2³⁰. Sampling can miss peaks and RSS may double-count shared pages. The `fit` model covers fitting only. The `back_grid_plus_500_gap` sensitivity test adds the historical dense measurement minus the dense model to the other cases. It puts projected host use near 142 GiB at 500 atoms. The 1,000- and 2,000-atom rows are extrapolations. A useful sparse implementation still needs a positive-definite local representation and a memory reduction across the density and derivative stages.
