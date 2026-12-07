#ifndef JMTucker_MFVNeutralino_CaloJetVariations_h
#define JMTucker_MFVNeutralino_CaloJetVariations_h

// Calo-jet energy scale (JES) and resolution (JER) variations for the
// displaced-dijet trigger offline cuts.
//
// The displaced-dijet paths (HT430/HT350 DisplacedDijet40, HT650 DisplacedDijet60/80)
// cut offline on calo-jet pT and calo HT. JERC only provides JES/JER for PF jets, so we
// follow EXO-19-021 (AN-2023/065):
//
//   JES: scale every calo jet by (1 +/- jes_shift), on top of the nominal JES uncertainty
//        (which is already inside the trigger scale-factor uncertainty). Default 10%.
//   JER: smear calo jets with the JERC stochastic method using the PF-jet numbers with
//          sigma_JER -> 2 sigma_JER,   s_JER -> 2 s_JER - 1,
//        pT -> pT (1 + N(0, sigma_JER) sqrt(s_JER^2 - 1)).
//        We do not use the scaling method (E -> E_gen + s (E - E_gen)) of the JERC hybrid recipe:
//        our calo jets are slimmedCaloJets without JECs (their pT is ~0.8 of the matching PF jet),
//        so E - E_gen is dominated by the calo response and the scaling method would shift the
//        calo-jet scale down by several percent instead of widening the resolution.
//        sigma_JER comes from the UL PtResolution text files in data/JER, at a fixed rho
//        (MFVEvent does not store rho). s_JER and its uncertainty come from
//        jmt::UncertTools::jer_sf, the same table jer_pt uses. jer uses the central s,
//        jer_up / jer_down use s +/- its uncertainty.
//        The Gaussian draws are seeded per event from (run, lumi, event), so every module
//        that applies the same variation to the same event gets the same smeared jets.
//
// The nominal variation returns the stored calo-jet pT unchanged, so nominal selections are
// unaffected. Each variation runs in its own MiniTree path (see MiniTree_cff.py), so the
// nominal tree never changes and each variation tree holds exactly the events that pass
// with the varied jets.

#include <memory>
#include <string>
#include <vector>

struct MFVEvent;
namespace edm { class EventID; }
namespace JME { class JetResolution; }

namespace mfv {
  enum class CaloJetVariation { nominal, jes_up, jes_down, jer, jer_up, jer_down };

  // Accepts "nominal", "jes_up", "jes_down", "jer", "jer_up", "jer_down"; throws otherwise.
  CaloJetVariation parse_calo_jet_variation(const std::string& name);

  class CaloJetVariator {
  public:
    CaloJetVariator(const std::string& variation, double jes_shift, double jer_rho);
    ~CaloJetVariator();

    bool is_nominal() const { return variation_ == CaloJetVariation::nominal; }

    // Calo-jet pT after the variation, one entry per calo jet in mevent, in the stored order.
    std::vector<float> varied_pt(const MFVEvent& mevent, const edm::EventID& id) const;

  private:
    double smear_factor(const MFVEvent& mevent, int icalo, double gauss) const;

    const CaloJetVariation variation_;
    const double jes_shift_;
    const double jer_rho_;
    std::unique_ptr<JME::JetResolution> resolution_; // only loaded for the JER variations
  };
}

#endif
