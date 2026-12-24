# Equal-radius quadrature and screened auxiliary tails

For these Γ-point HSE06 tests the best joint result used `RIRS_QUAD=60x974:0:1e-12:becke2:equal:tail`. It is opt-in. The historical ABACUS v3.11.0-beta15 series covers the partition work through `eec7eeb`, the screened extension `e7068b7`, independent scale factors `e5c1ae1` and shortened support `bceead3`. The SCF and frozen-density measurements used matched research builds including derivative probes. No default grid, potential table or Libxc definition changed.

## Representative forces

Errors below are RI-RS minus the [same-NAO references](../05-nao-force-waterfall/README.md) in meV/Å. Each pair is **four-centre FFT-Poisson / global RI-V**. These are three selected x components. No bound on the other components follows.

| Component | Frozen exchange error | Self-consistent total force error |
|---|---:|---:|
| Si₈ Si5 | −0.41353 / −0.43239 | −0.59676 / −0.60915 |
| MgO (8 atoms) O1 | −0.16579 / +0.10726 | −0.12805 / +0.15513 |
| BaTiO₃ (5 atoms) Ti1 | −0.40467 / −0.35080 | +0.69799 / +0.75690 |

Use [forces.csv](forces.csv) for both the cosine and M4 results. `ex0` and `ex1` subtract the frozen references, `tot0` and `tot1` subtract the total references. The largest absolute discrepancies for the selected cosine rule are 0.4324 and 0.7569 meV/Å respectively. M4 at radial scale 0.8 was tested only at fixed density. The Si reference total force changed by 0.0568 meV/Å on halving the step. The five-atom cell shows sensitivity to the charge grid.

## What changed

* The [partition comparison](partition.csv) separates normalization from the Bragg shift. The original fixed 2.5 bohr difference switch becomes a dimensionless pair coordinate when a normalized partition is selected. `:becke2:equal` uses two Becke iterations and zero radius shift. `:ssf` selects the SSF switch. `:m4` and `:mk` change the radial mapping. The [frozen scan](frozen_scan.csv) records errors in meV/Å and retained points. The peak Lebedev count alone does not determine accuracy.
* An erfc-screened auxiliary potential can still be finite at the old table endpoint. Smoothing the last interval suppresses a physical tail. `:tail` recomputes the potential through at least the auxiliary radius plus 4.4/ω bohr and tapers the value and slope over the final 0.4/ω. At ω = 0.11 bohr⁻¹, the added support is 40 bohr before mesh rounding.
* For MgO with equal radii, the original 4.2 multiplier gave 20.95350 meV/Å, smoothing gave 18.69845 and extension gave 24.34093. The latter agrees within 1e−6 meV/Å with an independent 6.5 multiplier. Shortening support to `:tail=3.8` shifts this component by about −0.000074 meV/Å. [Support sweep](mgo_support.csv) columns eV, fx and xx give frozen exchange energy in eV, force in meV/Å and stress in kbar.

## Two stress checks

At fixed density, [five-point checks](mgo_frozen_fd.csv) use Cartesian steps in Å for dx and dimensionless strain for xx. For strain multiply the first lattice vector by 1 + ε, keep fractional coordinates fixed and divide the negative energy derivative by the central volume. At h = 0.0002, the equal-radius long-table analytic xx exchange stress differs from its five-point value by −0.00003204 kbar.

The **total SCF** residual has a separate origin. [Density replay](mgo_xc.csv) reconstructs density and gradients on each strained mesh and compares the Libxc 7.2.1 energy difference with the central density and gradient derivatives. On the 288³ mesh with the earlier MK + Becke2 smooth table, 2,837 points crossed the HSE06 reduced-gradient branch at s = 1. At h = 0.0002 the predicted jump is +0.320357 kbar, versus +0.320353 kbar in the XC replay and +0.316999 kbar in the full calculation. The latter leaves −0.003358 kbar after subtracting the prediction. The new equal-radius long-table calculation gives +0.324133 kbar total and +0.320661 kbar from the jump. XC 428 denotes HSE06. Other IDs are controls. The magnitude depends on the mesh and step.

## Supercell cost

Four V100s, one rank per card and seven CPU threads per rank. Steady EXX is the mean after the first update using the slowest rank at each update. `u974` means 60×974 uniform and `p1202` means 60×1202 pruned. The last two columns compare the conservative long table with the original prototype over **120 or 405 forces and all nine stress entries**. The prototype is a comparison point, without an absolute supercell reference.

| Cell and grid | Original EXX (s) | Equal + tail (s) | Short + loose (s) | Max force change (meV/Å) | Max stress change (kbar) |
|---|---:|---:|---:|---:|---:|
| 40 u974 | 24.73 | 40.50 | 26.40 | 1.0742 | 0.01175 |
| 40 p1202 | 20.57 | 32.20 | 24.56 | 0.4730 | 0.00678 |
| 135 u974 | 69.50 | 82.00 | 58.47 | 1.0721 | 0.01219 |
| 135 p1202 | 49.10 | 67.73 | 54.34 | 0.4721 | 0.00603 |

[Supercell runs](supercells.csv) include the four `:tail=3.8` timings with a 1e−7 weight threshold. This combination failed the MgO frozen xx stress check with a residual of −0.05313 kbar against a 0.005 kbar tolerance. At 1e−9 the two strain steps passed, but there are no supercell timings at that threshold. At the original 1e−12 threshold, short support on 40 p1202 took 25.76 s with a maximum absolute force change of 0.000294 meV/Å versus the conservative run. The optimized build also skips unused image lists. Runs used different allocations, so timings cannot isolate a single change. Peak GPU memory in MiB was sampled every 250 ms.

## Reproduction

Use the [asset and build guide](../README.md#additional-inputs), [small-cell settings](../05-nao-force-waterfall/inputs) and [launch variables](../07-mpi-grids/README.md#reproduction). Set `RIRS_QUAD` to the exact `quad` column. For the three small cells set `cal_stress 1`, retain the reported XC backend and use the same centre density at each displacement for the frozen probe. For the supercells use the [40-atom](../01-bto40-grid-accuracy) and [135-atom](../03-bto-scale-135-320-500) distorted geometries. For translation tests add (0.0023, 0.0039, 0.0047) in fractional coordinates, wrap into the cell and append `:anchored` to recover the sublattice origin.

[Deltas](deltas.csv) subtract the named base at the same geometry or the unshifted centre for translations. Energy is meV/cell, force meV/Å and stress kbar. Signed peaks retain the sign of the largest absolute component. `prior`, `bench` and `speed` identify the original series, long-table checks and short-table checks. Only centres were tested for the optimized build.
