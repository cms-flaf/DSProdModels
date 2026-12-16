"""H (single Higgs boson), POWHEG + Pythia8.

The cards produce the Higgs boson **undecayed** (`hdecaymode -1`), as the central CMS POWHEG
gridpacks do, so this model is tied to a production mode but not to a final state. A point names
both, with the tokens of the corresponding central dataset on DAS
(`GluGluHto2Mu_M-125_TuneCP5_13p6TeV_powheg-pythia8` -> production mode `GluGluH`, final state
`2Mu`):

    production_mode: GluGluH    -> cards      <comEnergy>/cards/GluGluH/powheg.input
    final_state: 2Mu            -> fragment   <comEnergy>/fragments/GluGluH_2Mu_M-<mass>.py

Unlike X_HH's, a fragment here depends on the mass too -- the central fragments set `25:m0` -- and
on the production mode (`POWHEG:nFinal`, VBF's dipole recoil), and DSProd links fragments into
the release by their file name, so each (mode, final state, mass) has its own file.

Co-located per generator: the energy-specific inputs live in the `<comEnergy>/` subdirectory next
to this file; `com_energy(era)` selects which one. See the process README (`../README.md`).
"""

import os

from dsprod.registry import register_process
from dsprod.processes.base import (
    GridpackSpec,
    Point,
    ProcessCustomization,
    events_per_era,
)

_HERE = os.path.dirname(os.path.abspath(__file__))

#: How the hard process is produced, keyed by the DAS production-mode token (which also names the
#: cards directory and the production-mode level of the gridpack store):
#:  * `process`: the POWHEG-BOX process the central gridpacks were built with;
#:  * `gridpack`: the gridpack name -- it carries the mode, since a production stores its
#:    gridpacks flat (`<output>/gridpacks/<gridpack-name>/`);
#:  * `name`: the point name, i.e. the central M-125 dataset name at the point's mass (2022-2023
#:    DAS spelling; the VBF fragment has the dipole recoil on in every campaign, whatever the name).
PRODUCTION_MODES = {
    "GluGluH": {
        "process": "gg_H_quark-mass-effects",
        "gridpack": "GluGluH_M-{mass}",
        "name": "GluGluHto{final_state}_M-{mass}_TuneCP5_13p6TeV_powheg-pythia8",
    },
    "VBFH": {
        "process": "VBF_H",
        "gridpack": "VBFH_M-{mass}",
        "name": "VBFHto{final_state}_M-{mass}_TuneCP5_withDipoleRecoil_13p6TeV_powheg-pythia8",
    },
}

#: The POWHEG-BOX and the release the central 13.6 TeV Higgs gridpacks were built with (their
#: `VERSION` file and the release their `runcmsgrid.sh` sets up). A gridpack built here uses the
#: same, so that `runcmsgrid.sh` sets up that release at LHE time as the central ones do.
POWHEG_SOURCE = "powhegboxV2_rev3987_date20220622.tar.gz"
BUILD_SCRAM_ARCH = "slc7_amd64_gcc10"
BUILD_CMSSW = "CMSSW_12_4_11_patch3"

#: LHAPDF set name baked into the central and generated H POWHEG gridpacks (`lhans1/2 325300`).
PDF = "NNPDF31_nnlo_as_0118_mc_hessian_pdfas"


@register_process
class H(ProcessCustomization):
    name = "H"
    generator = "Powheg"

    def com_energy(self, era=None):
        """Center-of-mass-energy subfolder for `era`: all current eras are Run3 (13.6 TeV)."""
        return "13p6TeV"

    def pdf(self, point, era=None):
        """LHAPDF set name for `point` (store directory level after `<comEnergy>`)."""
        if "pdf" in point.params:
            pdf = point.params["pdf"]
            if not isinstance(pdf, str) or pdf != PDF:
                raise ValueError(
                    f"point {point.name!r}: `H` cards use {PDF!r}, got `pdf`={pdf!r}"
                )
            return pdf
        return PDF

    def _cme_dir(self, era=None):
        return os.path.join(_HERE, self.com_energy(era))

    def production_mode(self, point):
        mode = str(point.params.get("production_mode", ""))
        if mode not in PRODUCTION_MODES:
            raise ValueError(
                f"point {point.name!r}: `production_mode` must be one of "
                f"{sorted(PRODUCTION_MODES)}, got {point.params.get('production_mode')!r}"
            )
        return mode

    def _cards_dir(self, point, era=None):
        return os.path.join(self._cme_dir(era), "cards", self.production_mode(point))

    def validate(self, point):
        """Refuse a point whose name is not the one its parameters give.

        The name is the dataset name and nothing downstream reads it, so `mass: 115` under a name
        ending in `M-135_...` would produce a good sample that no analysis can match to its mass.
        """
        expected = PRODUCTION_MODES[self.production_mode(point)]["name"].format(
            **point.params
        )
        self.pdf(point)
        if point.name != expected:
            raise ValueError(
                f"point {point.name!r} should be called {expected!r} by its parameters"
            )
        if not os.path.isfile(self.gen_fragment(point)):
            raise ValueError(
                f"point {point.name!r}: no gen fragment {self.gen_fragment(point)}"
            )

    def enumerate_points(self, process_cfg):
        events_per_job = process_cfg.get("events_per_job", 0)
        has_setup_pdf = "pdf" in process_cfg
        default_pdf = process_cfg.get("pdf")
        eras = process_cfg["eras"]
        points = []
        for p in process_cfg["points"]:
            params = {k: v for k, v in p.items() if k not in ("name", "events_total")}
            if "pdf" in params:
                if params["pdf"] == PDF:
                    del params["pdf"]
            elif has_setup_pdf and default_pdf != PDF:
                params["pdf"] = default_pdf
            points.append(
                Point(
                    process=self.name,
                    name=p["name"],
                    params=params,
                    events_total=events_per_era(p["events_total"], eras),
                    events_per_job=p.get("events_per_job", events_per_job),
                )
            )
        return points

    def gridpack(self, point, era=None):
        return GridpackSpec(
            generator=self.generator,
            cards_template=self._cards_dir(point, era),
            card_files=("powheg.input",),
            process=PRODUCTION_MODES[self.production_mode(point)]["process"],
            powheg_source=POWHEG_SOURCE,
            scram_arch=BUILD_SCRAM_ARCH,
            cmssw=BUILD_CMSSW,
        )

    def gen_fragment(self, point, era=None):
        mode = self.production_mode(point)
        fs = point.params.get("final_state")
        mass = point.params.get("mass")
        return os.path.join(self._cme_dir(era), "fragments", f"{mode}_{fs}_M-{mass}.py")

    def gridpack_name(self, point):
        # final-state independent: the Higgs boson leaves POWHEG undecayed
        template = PRODUCTION_MODES[self.production_mode(point)]["gridpack"]
        return template.format(**point.params)

    def gridpack_rel_path(self, point, era=None):
        # <process>/<generator>/<comEnergy>/<pdf>/<production_mode>/<gridpack-name>/
        return os.path.join(
            self.name,
            self.generator,
            self.com_energy(era),
            self.pdf(point, era),
            self.production_mode(point),
            self.gridpack_name(point),
            "gridpack.tar.xz",
        )

    def render_gridpack_cards(self, point, out_dir):
        """`<name>.input`: the mode's card with the point's mass as `hmass`. Nothing else changes
        with the mass -- the width and `hfact` stay at the M-125 values, as in the central M-120
        and M-130 gridpacks (see the cards README)."""
        name = self.gridpack_name(point)
        with open(os.path.join(self._cards_dir(point), "powheg.input")) as f:
            text = f.read()
        if text.count("__MASS__") != 1:
            raise ValueError(
                "the POWHEG card must carry exactly one __MASS__ placeholder"
            )
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, f"{name}.input"), "w") as f:
            f.write(text.replace("__MASS__", str(int(point.params["mass"]))))
        return name
