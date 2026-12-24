#ifndef JMTucker_MFVNeutralino_HistosHelpers_h
#define JMTucker_MFVNeutralino_HistosHelpers_h

#include <cmath>

#include "TH1F.h"
#include "TH2F.h"
#include "JMTucker/MFVNeutralinoFormats/interface/VertexAux.h" // Recognize vertex quantities (mass, sumpt)
#include "CommonTools/UtilAlgos/interface/TFileService.h" // Access TFileService

using std::vector;

/*
Helper file written by Yuqing
*/


inline std::string combine_labels_w_brackets(const std::vector<std::string>& labels) { // put any amount of text into brackets
  std::string result = "";
  for (const std::string& label : labels) {
    if (label.empty()) {continue;}
    if (!result.empty()) {result += ", ";}
    result += label;
  }
  if (!result.empty()) {
    result = " [" + result + "]";
  }
  return result;
}

// Generic *TH1F series maker, using defined tags and labels. Only loops over 1 dimension.
template <size_t N, typename TagFunc, typename LabelFunc>
inline void make_TH1F_split(edm::Service<TFileService>& fs, TH1F* (&hs)[N], const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax, TagFunc get_tag, LabelFunc get_label, const bool label_first = false) {
  for (int i = 0; i < int(N); ++i) {
    const std::string label = get_label(i);
    hs[i] = fs->make<TH1F>(
      TString::Format("%s%s", name, get_tag(i).c_str()),
      TString::Format(";%s;%s", (label_first ? label + xlabel : std::string(xlabel) + label).c_str(), ylabel),
      nbins, xmin, xmax
    );
  }
}

inline void make_TH1F_regular(edm::Service<TFileService>& fs, TH1F*& h, const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax) {
  h = fs->make<TH1F>( // Make a normal plot
    name,
    TString::Format(";%s;%s", xlabel, ylabel),
    nbins, xmin, xmax
  );
}

inline double get_caloht(const MFVEvent& event, const double min_pt = 30.0) {
  double caloht = 0.0;
  int ncalojets = event.calo_jet_pt.size();
  for (int i = 0; i < ncalojets; ++i) {
    if (event.calo_jet_pt[i] > min_pt and fabs(event.calo_jet_eta[i]) < 2.5) caloht += event.calo_jet_pt[i];
  }
  return caloht;
}



namespace remove_bad_regions {

  inline bool pass_an_calo_jet_requirements(const MFVEvent& event, size_t n) { // Does the nth CaloJet pass our requirements?
    return fabs(event.calo_jet_eta[n]) < 2.5;
  }

  static const bool remove_calojet_by_etaphi = true;

  static const bool check_calojet_etaphi(const MFVEvent& event, size_t n) {
    if (!remove_calojet_by_etaphi) return true;
    float eta = event.calo_jet_eta[n];
    float phi = event.calo_jet_phi[n];

    if (((-0.5<eta && eta<2) && (2.6<phi && phi<3.15)) ||
          ((-1.6<eta && eta<1.6) && (0.3<phi && phi<1.1)) ||
          ((-1.5<eta && eta<2.0) && (-2.7<phi && phi<-2))) {
      return false;
    }
    return true;
  }

}



namespace pt_helpers {
  // Throw out low-pT events

  enum pt_region {
    pt_none = -1,
    pt_all,
    pt_keep
  };

  static const bool filter_seed_tracks_w_low_pt = false; // Flag for filtering all low-pT seed tracks. Turn on to filter tracks.

  static const float pt_cut = 4.0; // GeV

  static const int pt_num_regions = 2;

  // Convert pt_cut to something like "2" or "2p5"
  static const int int_ptcut = int(pt_cut);
  static const int dp_ptcut = int(pt_cut * 10) % 10;
  static const std::string pt_tag = std::to_string(int_ptcut) + (dp_ptcut > 0 ? "p" + std::to_string(dp_ptcut) : "");
  static const std::string pt_dp_tag = std::to_string(int_ptcut) + (dp_ptcut > 0 ? "." + std::to_string(dp_ptcut) : "");

  static const std::string pt_region_tags[pt_num_regions] = {
    "",
    "_ptgt" + pt_tag
  };

  static const std::string pt_region_names[pt_num_regions] = {
    "",
    "pT > " + pt_dp_tag + " GeV"
  };
  

  inline pt_region get_general_pt_region(const double pt) {
    if (pt > pt_cut) {
      return pt_keep;
    }
    return pt_none;
  }


  static const bool remove_vertex_w_low_pt_track = false;

  template <typename VertexAuxT>
  inline bool remove_vertex(const VertexAuxT& aux) {
    if (!remove_vertex_w_low_pt_track) { return false; }

    for (int i = 0; i < aux.ntracks(); ++i) {
      if (get_general_pt_region(aux.track_pt(i)) == pt_none) {
        return true;
      }
    }

    return false;
  }

}



namespace eta_helpers {
  
  enum eta_region {
    eta_none = -1,
    eta_all,
    eta_barrel,
    eta_endcap
  };

  static const bool split_by_eta = false;

  static const int eta_num_regions = split_by_eta ? 3 : 1;

  static const char* eta_region_tags[] = {
    "",
    "_barrel",
    "_endcap"
  };

  static const char* eta_region_names[] = {
    "",
    "barrel",
    "endcap"
  };


  // General eta region finder - later I might add ele, mu etas
  inline eta_region get_general_eta_region(const double eta) {
    if (abs(eta) < 1.4) {
      return eta_barrel;
    }
    return eta_endcap;
  }


  template <size_t N>
  inline void make_TH1F_eta(edm::Service<TFileService>& fs, TH1F* (&hs)[N], const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax) {
    make_TH1F_split(fs, hs, name, xlabel, ylabel, nbins, xmin, xmax,
      [](const int i) {return std::string(eta_helpers::eta_region_tags[i]);},
      [](const int i) {return std::string(eta_helpers::eta_region_names[i]) + " ";}, true);
  }

  // Eta region fillers
  inline void fill_general_eta(TH1F** hs, const double eta, const double val, const double w) {
    hs[int(eta_all)]->Fill(val, w);
    if (!split_by_eta) { return; }
    const int region = int(get_general_eta_region(eta));
    if (region >= 0) {
      hs[int(region)]->Fill(val, w);
    };
  }

  // Later, might want TH2F filler too
  
}



namespace pu_helpers {

  static const bool split_by_pu = false; // Switch to turn PU-splitting on and off

  static const int pu_n_entries = 4;

  static const int pu_num_regions = split_by_pu ? pu_n_entries+1 : 1;

  static const int pu_year = MFVNEUTRALINO_YEAR == 20161 || MFVNEUTRALINO_YEAR == 20162 ? 2016 : MFVNEUTRALINO_YEAR;


  static const int pu_cutoffs_2016[3] = {20, 30, 40}; // PU regions for each year
  static const int pu_cutoffs_2017[3] = {20, 30, 40};
  static const int pu_cutoffs_2018[3] = {20, 30, 40};

  static const char* pu_region_tags[] = {
    "",
    "_npv1",
    "_npv2",
    "_npv3",
    "_npv4"
  };


  inline const int* get_pu_cutoffs() {
    if (pu_year == 2016) {
      return pu_cutoffs_2016;
    }
    else if (pu_year == 2017) {
      return pu_cutoffs_2017;
    }
    return pu_cutoffs_2018;
  }

  static const int* pu_cutoffs = get_pu_cutoffs();


  inline std::string get_nth_pu_axislabel(const int n) { // For x-axis label
    if (n == 0) {
      return "";
    }
    if (n == 1) {
      return " (0 to " + std::to_string(pu_cutoffs[0] - 1) + " #PV)";
    }
    if (n < pu_n_entries) {
      return " (" + std::to_string(pu_cutoffs[n-2]) + " to " + std::to_string(pu_cutoffs[n-1] - 1) + " #PV)";
    }
    return " (" + std::to_string(pu_cutoffs[pu_n_entries-2]) + "+ #PV)";
  }

  inline int get_pu_region(const int npv) {
    for (int i = 0; i < pu_n_entries - 1; ++i) {
      if (npv < pu_cutoffs[i]) {
        return i + 1;
      }
    }
    return pu_n_entries;
  }

  template <size_t N>
  inline void make_TH1F_PU(edm::Service<TFileService>& fs, TH1F* (&hs)[N], const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax) {
    make_TH1F_split(fs, hs, name, xlabel, ylabel, nbins, xmin, xmax,
      [](const int i) {return std::string(pu_helpers::pu_region_tags[i]);},
      pu_helpers::get_nth_pu_axislabel);
  }

  template <typename EventT>
  inline void fill_by_pu(TH1F** hs, const EventT& event, const double val, const double w) {
    hs[0]->Fill(val, w);

    if (!split_by_pu) { return; }

    hs[get_pu_region(event->npv)]->Fill(val, w);
  }

}



namespace hlt_trig_helpers {

  static const bool split_by_hlt = true; // Flag for whether to split histograms

  static const bool hlt_use_offline_sel = true; // Apply the corresponding offline selection for each trigger

  struct hlt_trig_info { // struct storing HLT trigger information
    int year;
    std::string path;
    std::string display_name;
    bool (*offline_sel)(const MFVEvent&) = nullptr;
  };

  static const int hlt_trig_year = MFVNEUTRALINO_YEAR == 20161 || MFVNEUTRALINO_YEAR == 20162 ? 2016 : MFVNEUTRALINO_YEAR; // Which year is stored in Year.h?

  static const int hlt_trig_num = hlt_trig_year == 2016 ? 5 : 4; // #triggers is hard-coded to match AN
  // static const int hlt_trig_num = 11;

  static const int hlt_trig_nentries = split_by_hlt ? hlt_trig_num + 1 : 1; // +1 for the "all" entry


  inline bool offline_di_bjet(const MFVEvent& event, const double pt_cut) { // Event has 2 jets above threshold with delta-eta<1.6, and has >=2 PF b-tagged jets
    int nbtags80 = 0;
    for (size_t i = 0; i < event.jet_pt.size(); ++i) {
      if (event.jet_pt[i] <= 80) {break;}
      if (event.is_btagged(i, 0)) {++nbtags80;}
    }
    if (nbtags80 < 2) {return false;}
    for (size_t i = 0; i < event.jet_pt.size(); ++i) {
      if (event.jet_pt[i] <= pt_cut) {break;}
      for (size_t j = 0; j < i; ++j) {
        // if (event.jet_pt[j] <= pt_cut) {break;}
        if (abs(event.jet_eta[i] - event.jet_eta[j]) < 1.6) {return true;}
      }
    }
    return false;
  }
  inline bool offline_di_bjet_2018(const MFVEvent& event) { return offline_di_bjet(event, 140); }
  // inline bool offline_di_bjet_2017(const MFVEvent& event) { return offline_di_bjet(event, 125); }
  inline bool offline_di_bjet_2017(const MFVEvent& event) { return offline_di_bjet(event, 140); } // temporarily tightening offline cuts
  inline bool offline_di_bjet_2016(const MFVEvent& event) { return offline_di_bjet(event, 110); }

  inline bool offline_tri_bjet(const MFVEvent& event, const double pt0, const double pt1, const double pt2, const double pt3, const double ht) {
    return event.nth_jet_pt(0) > pt0 && event.nth_jet_pt(1) > pt1 && event.nth_jet_pt(2) > pt2 && event.nth_jet_pt(3) > pt3 && event.jet_ht(30) > ht && event.nbtags(0) >= 3;
  }
  // inline bool offline_tri_bjet_2018(const MFVEvent& event) { return offline_tri_bjet(event, 95, 65, 60, 55, 425); }
  // inline bool offline_tri_bjet_2017(const MFVEvent& event) { return offline_tri_bjet(event, 90, 75, 55, 55, 350); }
  inline bool offline_tri_bjet_2018(const MFVEvent& event) { return offline_tri_bjet(event, 95, 75, 60, 55, 425); }
  inline bool offline_tri_bjet_2017(const MFVEvent& event) { return offline_tri_bjet(event, 95, 75, 60, 55, 425); }
  inline bool offline_skew_tri_bjet_2016(const MFVEvent& event) { return offline_tri_bjet(event, 100, 100, 35, 35, -1); }
  inline bool offline_symm_tri_bjet_2016(const MFVEvent& event) { return offline_tri_bjet(event, 50, 50, 50, 50, -1); }

  inline bool offline_general_displaced(const MFVEvent& event, const double caloht_cut, const double pt_cut) {
    double caloht = get_caloht(event);
    int ncalojets = event.calo_jet_pt.size();
    int ncalojetsptpass = 0;
    if (caloht <= caloht_cut || ncalojets < 2) {return false;}
    for (int i = 0; i < ncalojets; ++i) {
      if (!remove_bad_regions::check_calojet_etaphi(event, i)) continue;
      if (event.calo_jet_pt[i] > pt_cut && fabs(event.calo_jet_eta[i]) < 2.0) {++ncalojetsptpass;}
    }
    return ncalojetsptpass >= 2;
  }
  inline bool offline_default_disp_2018(const MFVEvent& event) { return offline_general_displaced(event, 430, 40); }
  inline bool offline_default_disp_2017(const MFVEvent& event) { return offline_general_displaced(event, 430, 40); }
  inline bool offline_default_disp_2016(const MFVEvent& event) { return offline_general_displaced(event, 470, 50); }
  inline bool offline_inclusive_disp_2018(const MFVEvent& event) { return offline_general_displaced(event, 650, 60); }
  inline bool offline_inclusive_disp_2017(const MFVEvent& event) { return offline_general_displaced(event, 650, 60); }
  inline bool offline_inclusive_disp_2016(const MFVEvent& event) { return offline_general_displaced(event, 800, 100); }

  static const vector<hlt_trig_info> hlt_trig_AN_list = { // Store the HLT trigger information: year applicable, path, and display name
    { 2016, "HLT_DoubleJetsC100_DoubleBTagCSV_p014_DoublePFJetsC100MaxDeta1p6_v", "di-bjet", offline_di_bjet_2016 },
    { 2016, "HLT_QuadJet45_TripleBTagCSV_p087_v", "symmetric tri-bjet", offline_symm_tri_bjet_2016 },
    { 2016, "HLT_DoubleJet90_Double30_TripleBTagCSV_p087_v", "skewed tri-bjet", offline_skew_tri_bjet_2016 },
    { 2016, "HLT_HT350_DisplacedDijet40_DisplacedTrack_v", "default displaced", offline_default_disp_2016 },
    { 2016, "HLT_HT650_DisplacedDijet80_Inclusive_v", "inclusive displaced", offline_inclusive_disp_2016 },

    { 2017, "HLT_DoublePFJets100MaxDeta1p6_DoubleCaloBTagCSV_p33_v", "di-bjet", offline_di_bjet_2017 },
    { 2017, "HLT_PFHT300PT30_QuadPFJet_75_60_45_40_TriplePFBTagCSV_3p0_v", "tri-bjet", offline_tri_bjet_2017 },
    { 2017, "HLT_HT430_DisplacedDijet40_DisplacedTrack_v", "default displaced", offline_default_disp_2017 },
    { 2017, "HLT_HT650_DisplacedDijet60_Inclusive_v", "inclusive displaced", offline_inclusive_disp_2017 },

    { 2018, "HLT_DoublePFJets116MaxDeta1p6_DoubleCaloBTagDeepCSV_p71_v", "di-bjet", offline_di_bjet_2018 },
    { 2018, "HLT_PFHT330PT30_QuadPFJet_75_60_45_40_TriplePFBTagDeepCSV_4p5_v", "tri-bjet", offline_tri_bjet_2018 },
    { 2018, "HLT_HT430_DisplacedDijet40_DisplacedTrack_v", "default displaced", offline_default_disp_2018 },
    { 2018, "HLT_HT650_DisplacedDijet60_Inclusive_v", "inclusive displaced", offline_inclusive_disp_2018 },
  };


  inline vector<hlt_trig_info> get_hlt_trig_list() { // Get the list of HLT triggers for the year specified in Year.h
    vector<hlt_trig_info> result;
    for (const hlt_trig_info& trig : hlt_trig_AN_list) {
      if (trig.year == hlt_trig_year) {
        result.push_back(trig);
      }
    }
    return result;
  }

  static const vector<hlt_trig_info> hlt_trig_list = get_hlt_trig_list();

  inline std::string get_nth_hlt_tag(const int n) { // Obtain nth tag (not display_name), padded with "_". Used for histogram names.
    if (n==0) {return "";} // 0th entry is "all"
    std::string tag = "_" + hlt_trig_list[n-1].display_name;
    std::replace(tag.begin(), tag.end(), ' ', '_');
    return tag;
  }

  inline std::string get_nth_hlt_displayname(const int n) {
    if (n==0) {return "";}
    return hlt_trig_list[n-1].display_name;
  }

  inline std::string get_nth_hlt_axislabel(const int n) {
    return combine_labels_w_brackets({get_nth_hlt_displayname(n)}); // return the " (___ trig)" label, if applicable
  }

  /*
  inline int which_hlt_trig(const hlt_trig_info& trig) { // Given a trigger object, find the index in hlt_trig_list
    for (int i = 0; i < hlt_trig_num; ++i) {
      if (trig.path == hlt_trig_list[i].path) {
        return i + 1; // 0 represents "all" triggers
      }
    }
    return -1;
  }
  */

  inline vector<int> get_hlt_path_indices() { // Return the indices of the 4-5 HLT paths in mfv::hlt_paths
    vector<int> result;
    for (const hlt_trig_info& trig : hlt_trig_list) {
      int path_i = -1;
      for (int i = 0; i < mfv::n_hlt_paths; ++i) {
        const std::string hlt_path = mfv::hlt_paths[i]; // Array of const char*
        if (hlt_path.find(trig.path) != std::string::npos) {
          path_i = i;
          break;
        }
      }
      if (path_i < 0) { throw ("Error: HLT trigger is not in mfv::hlt_paths."); }
      result.push_back(path_i);
    }
    return result;
  }

  static const vector<int> hlt_path_indices = get_hlt_path_indices();

  template <typename EventT>
  inline bool pass_hlt_and_offline(const int n, const EventT& event) {
    // For the nth trigger of hlt_trig_list (or of hlt_path_indices), check if the event passes the HLT trigger and the corresponding offline selection (if applicable)
    const int path_i = hlt_path_indices[n];
    if (event->found_hlt(path_i) && event->pass_hlt(path_i) &&
        (!hlt_use_offline_sel || !hlt_trig_list[n].offline_sel || hlt_trig_list[n].offline_sel(*event))
        ) {
      return true;
    }
    return false;
  }


  template <size_t N>
  inline void make_TH1F_HLT(edm::Service<TFileService>& fs, TH1F* (&hs)[N], const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax) {
    make_TH1F_split(fs, hs, name, xlabel, ylabel, nbins, xmin, xmax, get_nth_hlt_tag, get_nth_hlt_axislabel);
  }

  template <typename EventT>
  inline void fill_by_hlt(TH1F** hs, const EventT& event, const double val, const double w) {
    hs[0]->Fill(val, w);

    if (!split_by_hlt) { return; }

    bool found_trig = false;
    for (int i = 0; i < hlt_trig_num; ++i) {
      const int path_i = hlt_path_indices[i];
      if (event->found_hlt(path_i) && event->pass_hlt(path_i)) {
        found_trig = true;
        if (pass_hlt_and_offline(i, event)) {
          hs[i+1]->Fill(val, w);
        }
      }
    }
    if (found_trig == false) {
      throw ("Error: event does not fire any specified HLT trigger.");
    }
  }

}



namespace corr_2d_helpers { /*

  enum corr_2d_axes {
    dxy_ax,
    dxy_err_ax,
    pt_ax,
    pt_err_ax,
    eta_ax,
    phi_ax,
    nlayers_ax,
    npxlayers_ax,
    nstlayers_ax,
    dz_ax,
    dz_err_ax,
  };

  static const int corr_2d_num_axes = 11;

  static const char* corr_2d_tags[corr_2d_num_axes] = {
    "_dxy",
    "_dxy_err",
    "_pt",
    "_pt_err",
    "_eta",
    "_phi",
    "_nlayers",
    "_npxlayers",
    "_nstlayers",
    "_dz",
    "_dz_err"
  };

  static const char* corr_2d_ax_labels[corr_2d_num_axes] = {
    "dxy (cm)",
    "#sigma(dxy) (cm)",
    "p_{T} (GeV)",
    "#sigma(p_{T})/p_{T} (GeV)",
    "#eta",
    "#phi",
    "# layers",
    "# pixel layers",
    "# strip layers",
    "dz (cm)",
    "#sigma(dz) (cm)"
  };

  static const vector<vector<double>> corr_2d_bins = {
    {100, -0.5, 0.5}, // dxy
    {30, 0, 0.03}, // dxy_err
    {300, 0, 300}, // pt
    {50, 0, 0.5}, // pt_err
    {40, -2.6, 2.6}, // eta
    {40, -3.15, 3.15}, // phi
    {30, 0, 30}, // nlayers
    {10, 0, 10}, // npxlayers
    {20, 0, 20}, // nstlayers
    {80, -0.2, 0.2}, // dz
    {60, 0, 0.15} // dz_err
  };*/

}



namespace make_multi_dim_plot {
  // Make a plot of up to 3 dimensions: which HLT it passes, whether quality cuts are turned on, and other quantities to be investigated (Event or Vertex histograms)
  
  static const bool make_multi_dim_plot = true;


  // EVENT QUALITY CUTS

  static const bool apply_evt_qual = true; // Flag for whether to apply event quality cuts (selections that make data match MC better)

  static const int evt_qual_num = apply_evt_qual ? 2 : 1; // Number of event quality cut regions

  struct event_cut_info {
    std::string name;
    bool enabled;
    bool (*pass)(const MFVEvent&);
    std::string hist_tag="";
    std::string axis_label="";
  };

  inline bool evt_qual_npv(const MFVEvent& event) {
    return event.npv >= 25 && event.npv < 26;
  }

  inline bool evt_qual_ht(const MFVEvent& event) { // Event selection for HT
    return event.jet_ht(40) > 700;
  };

  inline bool evt_qual_njets(const MFVEvent& event) {
    return event.njets() < 8;
  }

  inline bool evt_qual_nbtags(const MFVEvent& event) {
    return event.nbtags(0) < 5;
  }

  static const std::vector<event_cut_info> event_quality_cuts = {
    {"npv", true, evt_qual_npv},
    {"ht", true, evt_qual_ht},
    {"njets", true, evt_qual_njets},
    {"nbtags", true, evt_qual_nbtags}
  };

  inline bool pass_event_quality(const MFVEvent& event) {
    if (!apply_evt_qual) { return false; }
    for (const event_cut_info& sel : event_quality_cuts) {
      if (sel.enabled && !sel.pass(event)) {
        return false;
      }
    }
    return true;
  };

  inline std::string get_evt_qual_tag(const int n) {
    if (n == 0) {return "";}
    return "_evtqual";
  }

  inline std::string get_evt_qual_label(const int n) {
    if (n == 0) {return "";}
    return "w quality cuts";
  }


  // EVENT SPECIAL CUTS

  static const bool apply_additional_evt_cuts = false;

  static const std::vector<event_cut_info> event_special_cuts = { // No special cuts I want to investigate, so far...
  };

  static const int evt_cut_num = apply_additional_evt_cuts ? event_special_cuts.size() + 1 : 1;

  inline std::string get_nth_evt_cut_tag(const int n) {
    if (n == 0) {return "";}
    return event_special_cuts[n-1].hist_tag;
  }

  inline std::string get_nth_evt_cut_label(const int n) {
    if (n == 0) {return "";}
    return event_special_cuts[n-1].axis_label;
  }


  // VERTEX SPECIAL CUTS

  static const bool apply_additional_vtx_cuts = true; // Flag for whether to apply additional vertex cuts

  inline bool vtx_m5_sumpt(const MFVVertexAux& vtx) {
    return vtx.mass[mfv::PTracksOnly] >= 5.5 && vtx.sumpt() >= 10.0;
  };

  struct vertex_cut_info {
    std::string name;
    bool (*pass)(const MFVVertexAux&);
    std::string hist_tag="";
    std::string axis_label="";
  };

  static const std::vector<vertex_cut_info> vertex_special_cuts = {
    // Comment out anything that should not occupy a separate histogram.
    {"m5 and sumpt", vtx_m5_sumpt, "_m5sumpt", "m_{trk} and #Sigma p_{T} cuts"},
  };

  inline std::string get_nth_vtx_cut_tag(const int n) {
    if (n == 0) {return "";}
    return vertex_special_cuts[n-1].hist_tag;
  }

  inline std::string get_nth_vtx_cut_label(const int n) {
    if (n == 0) {return "";}
    return vertex_special_cuts[n-1].axis_label;
  }

  static const int vtx_cut_num = apply_additional_vtx_cuts ? 2 : 1;


  // APPLYING ALL EVENT CUTS

  inline std::string get_evt_plot_tag(const int hlt_i, const int qual_i, const int cut_i) {
    return hlt_trig_helpers::get_nth_hlt_tag(hlt_i) + get_evt_qual_tag(qual_i) + get_nth_evt_cut_tag(cut_i);
  }

  inline std::string get_evt_plot_axislabel(const int hlt_i, const int qual_i, const int cut_i) {
    return combine_labels_w_brackets({
      hlt_trig_helpers::get_nth_hlt_displayname(hlt_i), get_evt_qual_label(qual_i), get_nth_evt_cut_label(cut_i)
    });
  }

  template <typename TH, size_t N1, size_t N2, size_t N3, typename... Args>
  inline void make_TH_evt_HLT_qual(edm::Service<TFileService>& fs, TH* (&hs)[N1][N2][N3], const char* name, const char* xlabel, const char* ylabel, const Args... args) {
    for (int i = 0; i < hlt_trig_helpers::hlt_trig_nentries; ++i) {
      for (int j = 0; j < evt_qual_num; ++j) {
        for (int k = 0; k < evt_cut_num; ++k) {
          hs[i][j][k] = fs->make<TH>(
            TString::Format("%s%s", name, get_evt_plot_tag(i, j, k).c_str()),
            TString::Format(";%s%s;%s", xlabel, get_evt_plot_axislabel(i, j, k).c_str(), ylabel),
            args...
          );
        }
      }
    }
  }
  template <size_t N1, size_t N2, size_t N3>
  inline void make_TH1F_evt_HLT_qual(edm::Service<TFileService>& fs, TH1F* (&hs)[N1][N2][N3], const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax) {
    make_TH_evt_HLT_qual(fs, hs, name, xlabel, ylabel, nbins, xmin, xmax);
  }
  template <size_t N1, size_t N2, size_t N3>
  inline void make_TH2F_evt_HLT_qual(edm::Service<TFileService>& fs, TH2F* (&hs)[N1][N2][N3], const char* name, const char* xlabel, const char* ylabel, const int nbinsx, const double xmin, const double xmax, const int nbinsy, const double ymin, const double ymax) {
    make_TH_evt_HLT_qual(fs, hs, name, xlabel, ylabel, nbinsx, xmin, xmax, nbinsy, ymin, ymax);
  }

  template <typename TH, typename EventT, size_t N1, size_t N2, size_t N3, typename... Args>
  inline void fill_TH_evt_HLT_qual(TH* (&hs)[N1][N2][N3], const EventT& event, const Args... args) {
    for (int i = 0; i < hlt_trig_helpers::hlt_trig_nentries; ++i) {
      bool pass_hlt = (i == 0);
      if (i > 0) {
        pass_hlt = hlt_trig_helpers::pass_hlt_and_offline(i-1, event);
      }
      if (!pass_hlt) {continue;}

      for (int j = 0; j < evt_qual_num; ++j) {
        if (j > 0 && !pass_event_quality(*event)) {continue;}

        for (int k = 0; k < evt_cut_num; ++k) {
          if (k > 0 && !event_special_cuts[k-1].pass(*event)) {continue;}

          hs[i][j][k]->Fill(args...);
        }
      }
    }
  }
  template <typename EventT, size_t N1, size_t N2, size_t N3>
  inline void fill_TH1F_evt_HLT_qual(TH1F* (&hs)[N1][N2][N3], const EventT& event, const double x, const double w) {
    fill_TH_evt_HLT_qual(hs, event, x, w);
  }
  template <typename EventT, size_t N1, size_t N2, size_t N3>
  inline void fill_TH2F_evt_HLT_qual(TH2F* (&hs)[N1][N2][N3], const EventT& event, const double x, const double y, const double w) {
    fill_TH_evt_HLT_qual(hs, event, x, y, w);
  }


  // APPLYING ALL VERTEX CUTS

  inline std::string get_vtx_plot_tag(const int hlt_i, const int qual_i, const int cut_i) {
    return hlt_trig_helpers::get_nth_hlt_tag(hlt_i) + get_evt_qual_tag(qual_i) + get_nth_vtx_cut_tag(cut_i);
  }

  inline std::string get_vtx_plot_axislabel(const int hlt_i, const int qual_i, const int cut_i) {
    return combine_labels_w_brackets({
      hlt_trig_helpers::get_nth_hlt_displayname(hlt_i), get_evt_qual_label(qual_i), get_nth_vtx_cut_label(cut_i)
    });
  }

  template <size_t N1, size_t N2, size_t N3>
  inline void make_TH1F_vtx_HLT_qual(edm::Service<TFileService>& fs, TH1F* (&hs)[N1][N2][N3], const char* name, const char* xlabel, const char* ylabel, const int nbins, const double xmin, const double xmax) {
    for (int i = 0; i < hlt_trig_helpers::hlt_trig_nentries; ++i) {
      for (int j = 0; j < evt_qual_num; ++j) {
        for (int k = 0; k < vtx_cut_num; ++k) {
          hs[i][j][k] = fs->make<TH1F>(
            TString::Format("%s%s", name, get_vtx_plot_tag(i, j, k).c_str()),
            TString::Format(";%s%s;%s", xlabel, get_vtx_plot_axislabel(i, j, k).c_str(), ylabel),
            nbins, xmin, xmax
          );
        }
      }
    }
  }

}


#endif
