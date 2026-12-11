# H -> mu mu, gluon fusion (GluGluH), POWHEG `gg_H_quark-mass-effects` + Pythia8 CP5, mH = 115 GeV.
#
# The gen fragment of the central samples
#   GluGluHto2Mu_M-125_TuneCP5_13p6TeV_powheg-pythia8
# from McM requests/get_fragment/HIG-Run3Summer22wmLHEGS-00361, byte-identical (md5 e3240dc2...)
# in all six campaigns: Run3Summer22, Run3Summer22EE, Run3Summer23, Run3Summer23BPix,
# RunIII2024Summer24 and its ext1. Reproduced verbatim except `25:m0`, set to this point's mass as
# the central request that runs the M-120 POWHEG gridpack does (GluGluHtoZG_Zto2L_M-120,
# HIG-Run3Summer22wmLHEGS-00281). DSProd's run_step overrides externalLHEProducer.args (the
# gridpack), nEvents, the LHE seed, source.firstRun and generator.comEnergy, so the args line
# below (the central M-125 gridpack) is provenance only.
import FWCore.ParameterSet.Config as cms

# Link to cards
# https://github.com/cms-sw/genproductions/tree/master/bin/Powheg/production/Run3/13p6TeV/Higgs/gg_H_quark-mass-effects_NNPDF31_13p6TeV
externalLHEProducer = cms.EDProducer(
    "ExternalLHEProducer",
    args=cms.vstring(
        "/cvmfs/cms.cern.ch/phys_generator/gridpacks/RunIII/13p6TeV/slc7_amd64_gcc10/Powheg/V2/gg_H_quark-mass-effects_NNPDF31_13p6TeV_M125_slc7_amd64_gcc10_CMSSW_12_4_11_patch3.tgz"
    ),
    nEvents=cms.untracked.uint32(5000),
    numberOfParameters=cms.uint32(1),
    outputFile=cms.string("cmsgrid_final.lhe"),
    scriptName=cms.FileInPath(
        "GeneratorInterface/LHEInterface/data/run_generic_tarball_cvmfs.sh"
    ),
    generateConcurrently=cms.untracked.bool(True),
)

import FWCore.ParameterSet.Config as cms
from Configuration.Generator.Pythia8CommonSettings_cfi import *
from Configuration.Generator.MCTunesRun3ECM13p6TeV.PythiaCP5Settings_cfi import *
from Configuration.Generator.Pythia8PowhegEmissionVetoSettings_cfi import *
from Configuration.Generator.PSweightsPythia.PythiaPSweightsSettings_cfi import *

generator = cms.EDFilter(
    "Pythia8ConcurrentHadronizerFilter",
    maxEventsToPrint=cms.untracked.int32(1),
    pythiaPylistVerbosity=cms.untracked.int32(1),
    filterEfficiency=cms.untracked.double(1.0),
    pythiaHepMCVerbosity=cms.untracked.bool(False),
    comEnergy=cms.double(13600.0),
    PythiaParameters=cms.PSet(
        pythia8CommonSettingsBlock,
        pythia8CP5SettingsBlock,
        pythia8PowhegEmissionVetoSettingsBlock,
        pythia8PSweightsSettingsBlock,
        processParameters=cms.vstring(
            "POWHEG:nFinal = 1",
            "25:onMode = off",  # turn OFF all H decays
            "25:onIfMatch = 13 -13",  # turn ON H->mu mu
            "25:m0 = 115.0",
        ),
        parameterSets=cms.vstring(
            "pythia8CommonSettings",
            "pythia8CP5Settings",
            "pythia8PowhegEmissionVetoSettings",
            "pythia8PSweightsSettings",
            "processParameters",
        ),
    ),
)

ProductionFilterSequence = cms.Sequence(generator)
