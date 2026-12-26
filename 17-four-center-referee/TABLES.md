# HSE06 reference tables

All energy differences are in meV per atom unless marked otherwise. Each row uses the cell and k mesh from its [input deck](runs/). Values are rounded after subtraction. See the [run table](summary.csv) and the [definitions](README.md) for the complete settings.

## Exchange on the initial PBE orbitals

The first two columns give exchange energies in eV per cell including the 25% hybrid fraction. The other columns compare the indicated approximation with the four-center value. X sets the LibRI screening thresholds to zero at 4.2 times the radial mesh extent. G uses global RI-V with a PCA threshold of 1e−4.

| System | Four-center (eV) | G (eV) | L error | X error | G error | R error |
|---|---:|---:|---:|---:|---:|---:|
| Water-24 | -198.65776116 | -198.65385150 | +24.8968 | -0.9051 | +0.1629 | +0.1640 |
| CO₂-12 | -207.74254040 | -207.73951073 | +46.7171 | -3.9851 | +0.2525 | +0.2647 |
| GaAs | -49.23100578 | -49.23082074 | +21.7764 | +5.4229 | +0.0925 | +0.5596 |
| MoS₂ | -65.47943753 | -65.47805364 | +58.8504 | +6.0609 | +0.4613 | +0.5324 |
| H₂O | -23.51725398 | -23.51691903 | +0.9763 | +0.8734 | +0.1116 | +0.1112 |

## Self-consistent changes

U sets the screening thresholds to zero at the default range. Y extends X from 4.2 to 5.5. The changes telescope from L to Y. The last column compares RI-RS to the original LibRI calculation.

| System | U − L | X − U | X − L | Y − X | R − L |
|---|---:|---:|---:|---:|---:|
| Water-24 | 0.000000 | -25.677794 | -25.677794 | -0.000634 | -24.550429 |
| CO₂-12 | 0.000000 | -50.693257 | -50.693257 | -0.000172 | -46.228470 |
| GaAs | 0.000000 | -17.465264 | -17.465264 | -0.000077 | -23.057166 |
| MoS₂ | +0.043241 | -53.023863 | -52.980621 | -0.000008 | -58.729468 |
| H₂O | 0.000000 | -0.102772 | -0.102772 | -0.000030 | -0.876936 |

## Same-basis Γ references

Each entry compares independent HSE06 total energies with the finer four-center reference. G uses the same auxiliary basis as R. The first column gives the FFT sizes per axis.

| System | Coarse / fine | Coarse − fine | L error | X error | G error | R error |
|---|---:|---:|---:|---:|---:|---:|
| Water-24 | 84 / 96 | +0.000017 | +24.715844 | -0.961950 | +0.164524 | +0.165415 |
| CO₂-12 | 84 / 108 | +0.000025 | +46.501338 | -4.191919 | +0.260217 | +0.272867 |
| H₂O | 144 / 180 | +0.000023 | +0.988645 | +0.885873 | +0.112168 | +0.111710 |

## HSE06 minus PBE

Subtract PBE with the same orbital basis or plane-wave cutoff. The last column gives the LCAO reference for Γ cells where self-consistent four-center exchange is available.

| System | PW 100 Ry | PW 130 Ry | PW 160 Ry | PW 200 Ry | L | X | R | Four-center |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Water-24 | -375.864 | -375.668 | -375.748 | -375.811 | -356.526 | -382.204 | -381.077 | -381.242 |
| CO₂-12 | -1223.646 | -1222.860 | -1222.985 | -1223.086 | -1173.226 | -1223.919 | -1219.454 | -1219.727 |
| GaAs | +5354.137 | +5348.051 | +5348.317 | +5348.186 | +5381.821 | +5364.356 | +5358.764 | n/a |
| MoS₂ | +207.618 | +207.613 | +207.611 | +207.610 | +320.589 | +267.608 | +261.859 | n/a |
| H₂O | +38.305 | +38.398 | +38.269 | +38.194 | +24.896 | +24.793 | +24.019 | +23.907 |

## Derivative shifts relative to PW at 200 Ry

The error is the largest absolute component of the LCAO shift minus the PW shift. Each shift is HSE06 minus PBE.

| System | L force (eV/Å) | R force (eV/Å) | L stress (kbar) | R stress (kbar) |
|---|---:|---:|---:|---:|
| Water-24 | 0.02716 | 0.04804 | 13.80372 | 1.29536 |
| CO₂-12 | 0.05399 | 0.05199 | 17.09598 | 2.20968 |
| GaAs | 0.00015 | 0.00015 | 14.51127 | 9.07769 |
| MoS₂ | 0.00288 | 0.00273 | 5.19421 | 0.49763 |
| H₂O | 0.04834 | 0.05019 | 0.02457 | 0.02575 |
