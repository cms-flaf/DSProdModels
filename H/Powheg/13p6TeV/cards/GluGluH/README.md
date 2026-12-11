# Cards: GluGluH (gluon fusion)

The directory name is the **production mode** in the DAS notation a point uses
(`production_mode: GluGluH`, from `GluGluHto2Mu_M-125_…`).

`powheg.input` is the card of the central gluon-fusion Higgs gridpacks,
cms-sw/genproductions
[`bin/Powheg/production/Run3/13p6TeV/Higgs/gg_H_quark-mass-effects_NNPDF31_13p6TeV/gg_H_quark-mass-effects_NNPDF31_13p6TeV.input`](https://github.com/cms-sw/genproductions/blob/a7fbf78aaae406efd6b8f14d8d5357c51a8c21fb/bin/Powheg/production/Run3/13p6TeV/Higgs/gg_H_quark-mass-effects_NNPDF31_13p6TeV/gg_H_quark-mass-effects_NNPDF31_13p6TeV.input)
(added in 3547216dde; unchanged at master a7fbf78a), with `hmass 125d0` replaced by the
placeholder `__MASS__`. Nothing else is changed.

- **POWHEG-BOX process:** `gg_H_quark-mass-effects` (top and bottom mass effects, `bottommass 4.75`),
  `hdecaymode -1` — the Higgs boson is left undecayed.
- **What changes with the mass:** `hmass` only. `hwidth 0.00407`, `hfact 60` and `masswindow 9999`
  stay at their M-125 values — exactly what the central M-120 and M-130 gridpacks did: their cards
  (`…_M-120_NNPDF31_13p6TeV.input`, `…_M-130_…`, genproductions 79401034af) differ from this one in
  `hmass` alone. DSProd's test (`test/test_powheg_gridpack.py`) checks that this card rendered at
  120 and 130 GeV matches the central M-120/M-130 gridpacks parameter by parameter.
- **Statistics:** `ncall1 550000`, `itmx1 7`, `ncall2 75000`, `itmx2 5`, folds 2/5/2,
  `nubound 50000` — the central values.

DSProd renders it per point (`__MASS__` → the point's mass) into `<NAME>.input`, `NAME` being the
gridpack name (`GluGluH_M-115`), and builds the gridpack with
`genproductions_scripts/bin/Powheg/run_pwg_condor.py -p f -i <NAME>.input -m gg_H_quark-mass-effects -f <NAME> -n 1000`
in `CMSSW_12_4_11_patch3` / `slc7_amd64_gcc10` with POWHEG-BOX `powhegboxV2_rev3987_date20220622`.
