# H (single Higgs boson)

Single Higgs boson production with POWHEG + Pythia8, as a scan in the Higgs boson mass. The cards
produce the Higgs boson **undecayed** (`hdecaymode -1`), which is why the model is called `H` and
not after a final state: the decay is chosen by the gen fragment. A point names its production
mode and its final state with the tokens the corresponding central dataset uses **on DAS**:

```yaml
  - name: GluGluHto2Mu_M-115_TuneCP5_13p6TeV_powheg-pythia8   # the central M-125 name at this mass
    production_mode: GluGluH                                  # -> cards/GluGluH/powheg.input
    final_state: 2Mu                                          # -> fragments/GluGluH_2Mu_M-115.py
    mass: 115
```

- **Registered name:** `H` (the `process:` key in a DSProd production setup).
- **Generator:** `Powheg` — POWHEG-BOX-V2 rev3987 gridpacks, built (when the store does not hold
  them) by `MakeGridpack` with `run_pwg_condor.py -p f` in `CMSSW_12_4_11_patch3` /
  `slc7_amd64_gcc10`, as the central 13.6 TeV Higgs gridpacks were; Pythia8 CP5 with the POWHEG
  emission veto.
- **Production modes shipped:** `GluGluH` — gluon fusion (`gg_H_quark-mass-effects`); `VBFH` —
  vector-boson fusion (`VBF_H`).
- **Final states shipped:** `2Mu` — `H -> mu mu`.

## The central setup these reproduce

Central production has POWHEG H→μμ only at **M-125**:
`GluGluHto2Mu_M-125_TuneCP5_13p6TeV_powheg-pythia8` and
`VBFHto2Mu_M-125_TuneCP5_withDipoleRecoil_13p6TeV_powheg-pythia8` (2022–2023 spelling; 2024:
`GluGluH-Hto2Mu_Par-M-125_…`, `VBFH-Hto2Mu_Par-M-125_…`). The masses around it exist only as
aMC@NLO (M-120, M-130) or not at all (M-115, M-135). This model produces the POWHEG setup at the
other masses, changing **only what depends on the mass**:

- **one gridpack per mode and mass, one recipe for all eras.** Every Run 3 campaign used the same
  M-125 gridpack per mode. The cards are those gridpacks' cards (cms-sw/genproductions, see
  [`cards/GluGluH/README.md`](Powheg/13p6TeV/cards/GluGluH/README.md)) with `hmass` the only
  placeholder — the Higgs width (4.07 MeV) and the damping stay at their M-125 values, exactly as in
  the central M-120 and M-130 POWHEG gridpacks, which differ from M-125 in `hmass` alone;
- **one fragment per mode and mass.** Every campaign used one byte-identical fragment per mode
  (ggF: 6 requests, md5 `e3240dc2…`; VBF: all, md5 `467eb7ae…`; the VBF one has the dipole recoil on
  in every campaign, although the 2023 and 2024 dataset names drop `withDipoleRecoil`). The
  fragments here are those, with only `25:m0` set to the point's mass — as the central requests
  that run the M-120 POWHEG gridpacks do (HIG-Run3Summer22wmLHEGS-00281, ggF;
  HIG-RunIII2024Summer24wmLHEGS-00997, VBF).

## Layout

```
setups/Run3_Hto2Mu.yaml          the production setup (one file for every era)
Powheg/
├── plugin.py                    the ProcessCustomization
└── 13p6TeV/
    ├── cards/
    │   ├── GluGluH/powheg.input  gg_H_quark-mass-effects card, hmass = __MASS__
    │   └── VBFH/powheg.input     VBF_H card, hmass = __MASS__
    └── fragments/               <production_mode>_<final_state>_M-<mass>.py
```

A fragment carries the mode and the mass in its file name because DSProd links it into a release
shared by every model by that name alone (an existing link of that name is reused).

## Production setup: `Run3_Hto2Mu.yaml`

**8 samples**: `GluGluH` and `VBFH` at mH = 115, 120, 130 and 135 GeV, in every Run 3 era. The
event counts are the central 2024 M-125 statistics per pb⁻¹ — the nominal Summer24 sample plus its
ext1, which together serve 2024–2026 (246 522 pb⁻¹) — applied to each era's luminosity and rounded
up to whole merged files of 50 000 events; the derivation is in the setup's header.

| era | NanoAOD | ggF per mass | VBF per mass |
|---|---|---|---|
| Run3_2022 | v12 | 200 000 | 400 000 |
| Run3_2022EE | v12 | 650 000 | 1 250 000 |
| Run3_2023 | v12 | 450 000 | 850 000 |
| Run3_2023BPix | v12 | 250 000 | 450 000 |
| Run3_2024 | v15 | 5 600 000 | 11 200 000 |

85.2 M events for the 8 samples: about 95 GB of v12 and 453 GB of v15 at the per-event sizes
measured on the X_HH samples.

## Submitting a production

Run the **final** task and LAW schedules everything upstream (`InstallCMSSW` → `ImportGridpack` /
`MakeGridpack` → `RunProd` → `NanoMergeTask`). Central production has none of these samples in any
era, so every era produces all 8 points. From the DSProd checkout after `source env.sh`:

```bash
SETUP=models/H/setups/Run3_Hto2Mu.yaml

law run NanoMergeTask --setup $SETUP --eras Run3_2022      --workflow crab
law run NanoMergeTask --setup $SETUP --eras Run3_2022EE    --workflow crab
law run NanoMergeTask --setup $SETUP --eras Run3_2023      --workflow crab
law run NanoMergeTask --setup $SETUP --eras Run3_2023BPix  --workflow crab
law run NanoMergeTask --setup $SETUP --eras Run3_2024      --workflow crab
```

The gridpacks of all four masses are in DSProdGridpacks, so `ImportGridpack` provides them. Should
one be missing (a new mass, or a checkout without the store), build it first with
`law run MakeGridpack --setup $SETUP --workflow htcondor`: the POWHEG build downloads the POWHEG-BOX
source and runs in the `cmssw-el7` container, which has been validated on HTCondor, not on CRAB.

!!! tip "Check before submitting"
    `--print-status -1` shows what LAW considers done versus pending without running anything, and
    `--test 100` produces a hundred events per point into `<output>_test`.

## Original sources

- **Cards** — cms-sw/genproductions
  [`bin/Powheg/production/Run3/13p6TeV/Higgs/`](https://github.com/cms-sw/genproductions/tree/a7fbf78aaae406efd6b8f14d8d5357c51a8c21fb/bin/Powheg/production/Run3/13p6TeV/Higgs)
  (`gg_H_quark-mass-effects_NNPDF31_13p6TeV/gg_H_quark-mass-effects_NNPDF31_13p6TeV.input`,
  `VBF_H_NNPDF31_13TeV/VBF_H_NNPDF31_13p6TeV.input`), the M-125 cards of the central gridpacks.
- **Gen fragments** — McM `requests/get_fragment/HIG-Run3Summer22wmLHEGS-00361` (ggF) and `-00362`
  (VBF); identical in the 2022EE (`HIG-Run3Summer22EEwmLHEGS-00295/-00296`), 2023
  (`HIG-Run3Summer23wmLHEGS-00932/-00933`), 2023BPix (`HIG-Run3Summer23BPixwmLHEGS-00898/-00899`)
  and 2024 (`HIG-RunIII2024Summer24wmLHEGS-00961/-00962`, ext1 `-02188/-02190`) requests.
- **Central gridpacks** — `/cvmfs/cms.cern.ch/phys_generator/gridpacks/RunIII/13p6TeV/slc7_amd64_gcc10/Powheg/V2/`:
  `gg_H_quark-mass-effects_NNPDF31_13p6TeV_M125_…` and `VBF_H_NNPDF31_13p6TeV_M125_…` (used by the
  central H→μμ samples), `gg_H_quark-mass-effects_M-1{20,30}_13p6TeV_…` and `VBF_H_M-1{20,30}_13p6TeV_…`
  (the central M-120/M-130 POWHEG gridpacks). All six are mirrored in
  [DSProdGridpacks](https://gitlab.cern.ch/cms-flaf/DSProdGridpacks) under
  `H/Powheg/13p6TeV/NNPDF31_nnlo_as_0118_mc_hessian_pdfas/<production_mode>/<production_mode>_M-<mass>/`,
  with M-115 and M-135 generated by DSProd; each gridpack's own README there records its origin.
