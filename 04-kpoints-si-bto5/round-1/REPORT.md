# First study on regular Bloch meshes

The primary Si series uses 16 ranks on 16 V100s, one thread per rank. Each row pairs native LibRI and the candidate in one allocation with the same 8 bohr TZDP input. Energy differences are candidate minus native, per cell. Force differences are maxima over all six Cartesian components. The wall clock covers launch through exit.

| Mesh | Becke grid | Job | Revision / build | ΔE meV | Max force difference eV/Å | LibRI / RI-RS wall s |
|---|---|---:|---|---:|---:|---:|
| 2³ | 256×3470 | 3874282 | k11, 484f57e / 3874250 | −5.00260 | 0.00089499 | 53.70 / 105.96 |
| 3³ | 120×2030 | 3874169 | k10, 1770893 / 3874069 | −4.01051 | 0.00174755 | 65.03 / 382.28 |
| 4³ | 120×2030 | 3874018 | k08, a2312db / 3873912 | −3.74300 | 0.00190436 | 71.19 / 1217.36 |

The eight-rank production scan used k08. Job 3874020 at 60×974 gave maxima of 0.00712105 and 0.00829387 eV/Å at 2³ and 4³. Job 3874021 at 60×1202 gave 0.00470420 and 0.00544772 eV/Å. Only one of these four passed 0.005 eV/Å. The independent 2³ Si2x check at 256×3470 used k08 in 3874019. Its analytic force differed from its own central difference by 0.00003953 eV/Å.

## Oxide diagnostic

BTO5 job 3873482 used the intermediate k04 build 3873462 from the 9f107be development stage on eight ranks. Ti1x was +1.50087714 eV/Å versus +1.50043629 eV/Å by central differences. Both displaced geometries were independently converged. Job 3873795 tested the native path in the baseline 3f68fc0 (3872822) and k06 (0007464, 3873550). In both, the fifth hybrid step lowered the total energy by about 26 eV and the gap collapsed from 2.92 to 0.046 eV. Both ended near −98085 eV, far from the candidate near −3583 eV. The cause remains unresolved. We exclude this branch from method accuracy and speedup comparisons.

The files contain the relevant [times and energies](timing.csv), [forces](forces.csv), [paired differences](pairs.csv) and [finite differences](fd.csv). The `run` field combines job and case. `app_s` covers launch to exit and `runner_s` is the program's internal timer. Ratios in `pairs.csv` use **native divided by RI-RS**. See the [reproduction guide](../README.md) and [second study](../round-2/REPORT.md).
