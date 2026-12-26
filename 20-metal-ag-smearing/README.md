# Metallic fcc Ag with HSE06

At [327b4bee](https://github.com/Stardust0831/abacus-develop/commit/327b4beef82bed025ffa8003e33895959e7d6eac), the 6³ Gaussian mesh gave a maximum occupied-level discrepancy of **3.896 meV** after Fermi alignment. Only Γ band 5 exceeded 2 meV. Within ±3 eV of the reference Fermi level the maximum was **1.105 meV**. The 32-atom cell yielded no converged pair for a force or stress comparison.

## Primitive cell

The lattice constant is 4.085 Å. A Γ-centered mesh with `symmetry 0` gave 36 or 112 representatives for 64 or 216 points, including eight self-inverse points on each mesh. Each run uses 24 bands, 19 electrons, 27 numerical atomic orbitals (7 bohr, 4s2p2d1f), scalar-relativistic SG15 PBE, `nspin 1`, 100/400 Ry wavefunction/density cutoffs and HSE06 (25% short-range exchange, ω = 0.11 bohr⁻¹). See [INPUT](runs/6_gaussian_rs/INPUT), [effective parameters](runs/6_gaussian_rs/OUT.Ag/INPUT.info), [STRU](runs/6_gaussian_rs/STRU) and [KPT](runs/6_gaussian_rs/KPT).

The [tight LibRI control](runs/6_gaussian_ref/INPUT) uses PCA 1e−6, density 1e−8, C, V and derivative thresholds 1e−7, and the default radial multiplier 1.5. RI-RS uses α = 6, automatic q groups, reuse and a 60×974 equal-radius Becke grid with tail 3.8. Both use Broyden mixing (0.35, history 12), SCF tolerances 1e−8 in density and 1e−7 eV per cell, at most 120 inner steps and 60 outer updates.

Differences in [comparisons.csv](tables/comparisons.csv) are RI-RS minus LibRI at the same mesh and smearing. F is the printed final free energy including entropy. Exchange already includes the hybrid fraction. Pressure is one third of the stress trace. The maximum covers all nine components.

| Mesh | Method | σ (Ry) | ΔF (meV/atom) | ΔEXX (meV/atom) | ΔEF (meV) | ΔP (kbar) | Max Δstress (kbar) |
|---|---|---:|---:|---:|---:|---:|---:|
| 4³ | Gaussian | 0.015 | −28.587632 | −28.004291 | −0.064462 | −11.320526 | 11.330411 |
| 6³ | Gaussian | 0.015 | −0.683806 | −0.114769 | −0.723707 | +0.080187 | 0.085569 |
| 4³ | Fermi–Dirac | 0.015 | −28.581066 | −27.993874 | −0.275397 | −11.328166 | 11.338140 |
| 4³ | Methfessel–Paxton | 0.015 | −28.587632 | −28.004291 | −0.064462 | −11.320526 | 11.330013 |
| 4³ | Methfessel–Paxton | 0.070 | −28.647881 | −27.987973 | −0.063731 | −11.369724 | 11.379624 |

The mesh change has a much larger effect than the choice of smearing at 4³. This test cannot separate periodic-image, quadrature, fitting and reference errors. Absolute k-point convergence remains open.

[Band statistics](tables/band_stats.csv) match ordered energies at each k, subtract each run's own Fermi level and weight the full mesh uniformly. Occupied means single-spin reference f > 1e−6. The 4d subset also requires E − EF > −15 eV and a summed d projection ≥ 0.5. See [bands](tables/bands.csv), [4d moments](tables/Ag4d.csv) and the [6³ projection](runs/6_gaussian_rs/OUT.Ag/pbands1.xml).

| Gaussian | Occupied count | Max / RMS (meV) | 4d count | 4d max / RMS (meV) |
|---|---:|---:|---:|---:|
| 4³ | 631 | 5.488 / 3.649 | 320 | 5.488 / 3.782 |
| 6³ | 2,061 | 3.896 / 0.222 | 1,080 | 0.355 / 0.120 |

All spectra come from SCF without virtual-band projection. Over all 24 bands the 6³ raw maximum reaches 1.429 eV. The [MP probe](tables/smearing.csv) increased σ alone. With w = 2mf/Nk for star multiplicity m, the printed RI-RS minimum f changed from −3.8808e−13 to −0.0164443. Seven full-mesh states then had f < −1e−8. Both [standard](runs/4_mp_rs/OUT.Ag/running_scf.log) and [wide](runs/4_mp_rs_sig-0.07/OUT.Ag/running_scf.log) runs converged. Signed weights can spoil positive definiteness in other cases.

## Ag-32 at Γ

The 2×2×2 conventional supercell has 608 electrons, 864 orbitals and 384 bands. Each Cartesian coordinate was displaced uniformly by up to 0.025 Å with seed 286. The [14 attempts](tables/gamma_status.csv) used Gaussian smearing, 0.015 Ry. A normal exit alone cannot qualify a result.

* [Dense](runs/1_gaussian_rs/stdout.log) reached 60 outer updates at 3.50069e−5 eV. Updating exchange every step also failed. Two native runs exhausted host memory and the [single-rank retry](runs/1_gaussian_ref_sep-0_mem-120_mpi-1/OUT.Ag/running_scf.log) reached the SCF limit.
* At [18](runs/1_gaussian_rl18/stdout.log) and [24 bohr](runs/1_gaussian_rl24/stdout.log) the first PCG solves reached 256 steps with true residuals 2.3778e−6 and 2.38294e−6 against 1e−7. Raising the limit to 2,048 still left unconverged SCFs. Both radii cover all 1,024 ordered pairs. Neither measures useful truncation or establishes linear scaling.
* At [10 bohr](runs/1_gaussian_rl10/stdout.log) the fit retained 896 pairs and encountered nonpositive curvature at step 9. This failure occurred without MP smearing. The [raw forces](tables/gamma_forces_raw.csv) and [stress](tables/gamma_stress_raw.csv) are diagnostics only.

On the separate 6³ primitive LibRI mesh, 33 of 216 folded density blocks lie beyond 18 bohr and carry 0.18184% of the squared norm. [Density support](tables/radius_support.csv) measures the density tail. It gives no direct bound on force or energy error.

## Reproduction

From this directory, Python 3.10+ and NumPy suffice for offline verification. The [verifier](scripts/verify.py) regenerates all 72 input files, compares them byte for byte and checks all 15 tables, including 11,328 band samples. The optional second and third commands write the tables separately.

```bash
python3 -B scripts/verify.py
python3 -B scripts/analyze.py recomputed
python3 -B scripts/density.py recomputed tables/density_blocks.csv
```

The [reader](scripts/read_ag.py) uses the SCF and console logs, k-point maps, eigenspectra, projections and resource samples. The [density analysis](scripts/density.py) recomputes shell and radius statistics from archived block norms. Omit its second argument after a fresh calculation to reconstruct the norms from DM(k). Density matrices and wavefunctions are omitted. The archive retains the original relative asset paths, with scheduler identifiers and process locations removed from metadata and console output.

For new calculations use the [shared preparation guide](../pseudopotentials_orbitals/README.md) to get the StandardOrbitals V2.0 ZIP. The [Ag potential](../pseudopotentials_orbitals/Ag_ONCV_PBE-1.0.upf) is included. The staging tool verifies both files against the [manifest](../pseudopotentials_orbitals/files.csv). Start in this study directory with absolute paths in `STANDARD`, `WORK` (a new directory) and `ABACUS_BIN`. Run on an allocated GPU node with Intel MPI and a comma-separated CUDA_VISIBLE_DEVICES list.

```bash
export STUDY="$PWD"
mkdir -p "$WORK"
python3 ../pseudopotentials_orbitals/prepare.py --zip "$STANDARD" runs/4_gaussian_rs "$WORK/material"
export PP_DIR="$WORK/material" ORB_DIR="$WORK/material"
cd "$WORK"
bash "$STUDY/scripts/run.sh" 4_gaussian_ref 4_gaussian_rs 6_gaussian_ref 6_gaussian_rs
bash "$STUDY/scripts/run.sh" 4_fd_ref 4_fd_rs 4_mp_ref 4_mp_rs 4_mp_ref_sig-0.07 4_mp_rs_sig-0.07
python3 "$STUDY/scripts/analyze.py" results
python3 "$STUDY/scripts/density.py" results
```

The [generator](scripts/cases.py) also accepts the Ag-32 names in [runs.csv](tables/runs.csv), for example `1_gaussian_rs 1_gaussian_rl18 1_gaussian_rl24 1_gaussian_rl10`. Use a separate work directory for retries. The memory suffix records the original allocation, which must be requested separately. The one-rank retry used `NRANK=1 NTHREAD=16`. The [launcher](scripts/run.sh) otherwise uses four ranks with four threads each, one visible V100 per rank. [Sampling](scripts/measure.py) sums rank RSS and process GPU memory at roughly 0.5 s intervals. Short peaks may be missed and shared pages counted more than once.

The [build recipe](scripts/build.sh) targets SM 70. In a fresh build directory set `ABACUS_SRC` to the extracted revision above, `LIBRI_DIR` to LibRI b0eff7a, `LIBCOMM_DIR` to LibComm 965bf90, `CEREAL_SRC` to cereal 1.3.2 and `LIBXC_ROOT` to Libxc 7.0.0, then run `bash "$STUDY/scripts/build.sh"`. The measured build used GCC 12.4, CMake 3.31.6, Intel MPI 2021.13, MKL 2024.2 and CUDA 12.4 on the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US). ScaLAPACK and native LibRI ran on CPU while RI-RS used its own CUDA kernels. Timings therefore mix backend and algorithm effects.
