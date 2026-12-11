#include "JMTucker/MFVNeutralino/interface/CaloJetVariations.h"

#include <algorithm>
#include <cmath>
#include <random>
#include "DataFormats/Provenance/interface/EventID.h"
#include "FWCore/ParameterSet/interface/FileInPath.h"
#include "FWCore/Utilities/interface/Exception.h"
#include "JetMETCorrections/Modules/interface/JetResolution.h"
#include "JMTucker/MFVNeutralinoFormats/interface/Event.h"
#include "JMTucker/Tools/interface/UncertTools.h"
#include "JMTucker/Tools/interface/Year.h"

namespace mfv {
  CaloJetVariation parse_calo_jet_variation(const std::string& name) {
    if (name == "nominal")  return CaloJetVariation::nominal;
    if (name == "jes_up")   return CaloJetVariation::jes_up;
    if (name == "jes_down") return CaloJetVariation::jes_down;
    if (name == "jer")      return CaloJetVariation::jer;
    if (name == "jer_up")   return CaloJetVariation::jer_up;
    if (name == "jer_down") return CaloJetVariation::jer_down;
    throw cms::Exception("Configuration") << "unknown calo_jet_variation '" << name
                                          << "': use nominal, jes_up, jes_down, jer, jer_up or jer_down";
  }

  namespace {
    // UL AK4 PF-jet pT resolution files (cms-jet/JRDatabase), one per era.
    const char* jer_resolution_file() {
#if defined(MFVNEUTRALINO_20161)
      return "JMTucker/MFVNeutralino/data/JER/Summer20UL16APV_JRV3_MC_PtResolution_AK4PFchs.txt";
#elif defined(MFVNEUTRALINO_20162)
      return "JMTucker/MFVNeutralino/data/JER/Summer20UL16_JRV3_MC_PtResolution_AK4PFchs.txt";
#elif defined(MFVNEUTRALINO_2017)
      return "JMTucker/MFVNeutralino/data/JER/Summer19UL17_JRV2_MC_PtResolution_AK4PFchs.txt";
#elif defined(MFVNEUTRALINO_2018)
      return "JMTucker/MFVNeutralino/data/JER/Summer19UL18_JRV2_MC_PtResolution_AK4PFchs.txt";
#else
#error bad year
#endif
    }

    bool is_jer(CaloJetVariation v) {
      return v == CaloJetVariation::jer || v == CaloJetVariation::jer_up || v == CaloJetVariation::jer_down;
    }
  }

  CaloJetVariator::CaloJetVariator(const std::string& variation, double jes_shift, double jer_rho)
    : variation_(parse_calo_jet_variation(variation)),
      jes_shift_(jes_shift),
      jer_rho_(jer_rho)
  {
    if (is_jer(variation_))
      resolution_.reset(new JME::JetResolution(edm::FileInPath(jer_resolution_file()).fullPath()));
  }

  CaloJetVariator::~CaloJetVariator() {}

  std::vector<float> CaloJetVariator::varied_pt(const MFVEvent& mevent, const edm::EventID& id) const {
    std::vector<float> pt(mevent.calo_jet_pt);

    switch (variation_) {
    case CaloJetVariation::nominal:
      break;

    case CaloJetVariation::jes_up:
    case CaloJetVariation::jes_down: {
      const double f = variation_ == CaloJetVariation::jes_up ? 1 + jes_shift_ : 1 - jes_shift_;
      for (float& p : pt) p *= f;
      break;
    }

    default: {
      // One Gaussian draw per calo jet, in stored order, seeded by the event id so the
      // same event always gets the same smearing (and jer, jer_up, jer_down share draws).
      const unsigned long long ev = id.event();
      std::seed_seq seq{ unsigned(id.run()), unsigned(id.luminosityBlock()), unsigned(ev & 0xffffffffULL), unsigned(ev >> 32) };
      std::mt19937_64 gen(seq);
      std::normal_distribution<double> gauss(0., 1.);
      for (size_t i = 0; i < pt.size(); ++i)
        pt[i] *= smear_factor(mevent, int(i), gauss(gen));
      break;
    }
    }

    return pt;
  }

  double CaloJetVariator::smear_factor(const MFVEvent& mevent, int ic, double gauss) const {
    const double pt  = mevent.calo_jet_pt[ic];
    const double eta = mevent.calo_jet_eta[ic];

    // EXO-19-021 substitution: sigma -> 2 sigma, s -> 2 s - 1.
    const double sigma = 2 * resolution_->getResolution(JME::JetParameters().setJetPt(pt).setJetEta(eta).setRho(jer_rho_));
    double sf = 1, sf_unc = 0;
    jmt::UncertTools::jer_sf(std::fabs(eta), sf, sf_unc);
    if (variation_ == CaloJetVariation::jer_up)   sf += sf_unc;
    if (variation_ == CaloJetVariation::jer_down) sf -= sf_unc;
    const double s = 2 * sf - 1;

    // Stochastic method for every calo jet (see the header for why not the scaling method).
    const double c = 1 + sigma * gauss * std::sqrt(std::max(s * s - 1, 0.));
    return std::max(c, 0.);
  }
}
