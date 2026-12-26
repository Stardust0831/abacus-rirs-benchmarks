# Post-SCF virtual bands with spin, smearing and MPI

[Draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) at [`77f09463`](https://github.com/Stardust0831/abacus-develop/commit/77f09463d209196fcd77db8c394c963f6ed3fb9f) extends the [virtual-band projection](../14-bandgap-virtual-bands/README.md) to collinear spin and distributed B and B+ calculations. These [14 runs](runs.csv) used the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US), 1–4× NVIDIA V100-SXM2-16GB. The measurements come from the development and reference builds described below. The final virtual-band implementation matched the files retained in the PR.

## Spin-resolved gaps

For [triplet O₂](runs/O2-wide/) with `nspin 2`, spin up and spin down have seven and five occupied bands. The table gives gap errors in meV relative to [native LibRI](runs/O2-libri/). Each spin uses its own valence-band maximum.

| Spin | Raw SCF | B+, 6 bands | B+, 10 bands | B+, 19 bands |
|---|---:|---:|---:|---:|
| Up | +866.641 | +42.691 | +12.362 | −2.205 |
| Down | +445.930 | +1.047 | +0.671 | +0.141 |

Increasing the window produced most of the improvement. For spin up, B alone gave +42.792, +12.459 and −2.102 meV. The B+ residual correction changed these by less than 0.2 meV. The separate [six-band run](runs/O2-virtual/) used a smaller residual grid.

On [SiV-15](runs/SiV220-virtual/), four GPUs converged after 164 outer updates. The two spins had 31 and 29 occupied bands. Both projected six virtual bands and returned `RIRS_VIRTUAL_STATE,0,0,0`. The total and exchange energies were unchanged. This case has no independent reference gap.

## GaAs-16 on four GPUs

The Γ supercell has 304 atomic orbitals, 84 physical bands and 72 occupied bands. Windows of 6 and 10 grew to 8 and 11 to include levels within 10 meV of the boundary. Each run returned 38 projected levels across B and B+. The entries below are maximum absolute differences in eV.

| Occupations | Same-state level, 4 vs 1 rank | Independent SCF gap | Independent SCF level | Final repeat gap |
|---|---:|---:|---:|---:|
| [Fixed](runs/GaAs16-v4-fixed/) | 2.2e−14 | 7.22e−13 | 5.142e−12 | [7.65e−13](runs/GaAs16-final-fixed/) |
| [Fermi–Dirac, 0.002 Ry](runs/GaAs16-v4-fd/) | 2.8e−14 | 8.66e−13 | 5.527e−12 | [6.93e−13](runs/GaAs16-final-fd/) |

[replay.csv](replay.csv) compares distributed projection with a serial recomputation using the same SCF state. Independent runs use a [fixed-occupation reference](runs/GaAs16-bands_dense/) or [smearing reference](runs/GaAs16-v1-fd/) on one GPU. Each gap uses the VBM from its own run. Individual levels varied by more than 1e−12 eV between independent runs.

[Metallic Al](runs/Al-virtual/) completed SCF on two GPUs. The [diagnostic](runs/Al-virtual/virtual_error.txt) rejected projection because normalized occupations lay more than 1e−6 from both zero and one. No projected gap was recorded.

## Reproduction and data

Stage a [run directory](runs/) with the [shared SG15 files](../pseudopotentials_orbitals/README.md#studies-15-and-16). Set the nonempty `RIRS_VIRTUAL_*` values from [runs.csv](runs.csv) and use one MPI rank per GPU with one OpenMP thread. For example, `O2-wide` uses `RIRS_VIRTUAL_BANDS="6 10 19"` and `RIRS_VIRTUAL_RESIDUAL="80 8 19"`.

* `base` identifies the earlier [`e51fc1eb`](https://github.com/Stardust0831/abacus-develop/commit/e51fc1eb1e34bce6611050d943b5dae08c7a748a) build. `virtual` identifies the development implementation. `replay` adds the serial check. `final` repeats both four-GPU tests after adding error synchronization and removing instrumentation.
* [virtual_bands.csv](virtual_bands.csv) lists occupations, windows, references and gaps. [projected_levels.csv](projected_levels.csv) gives individual levels and differences where a matched projected reference exists. Blank fields indicate unavailable comparisons.
* Each directory includes the inputs, `running_scf.log` and `eig_occ.txt`. [Projection records](runs/O2-wide/virtual_stdout.txt) preserve the spin markers, energies and state checks. In the replay runs, `REPLAY_BEGIN` and `REPLAY_END` delimit the serial calculation.
