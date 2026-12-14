#include "TH2F.h"
#include "TRandom3.h"
#include "CommonTools/UtilAlgos/interface/TFileService.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/VertexReco/interface/Vertex.h"
#include "DataFormats/VertexReco/interface/VertexFwd.h"
#include "DataFormats/PatCandidates/interface/Jet.h"
#include "FWCore/Framework/interface/EDAnalyzer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ServiceRegistry/interface/Service.h"
#include "JMTucker/Tools/interface/ExtValue.h"
#include "JMTucker/Tools/interface/Utilities.h"
#include "JMTucker/Tools/interface/Year.h"
#include "JMTucker/MFVNeutralinoFormats/interface/Event.h"
#include "JMTucker/MFVNeutralino/interface/EventTools.h"
#include "JMTucker/MFVNeutralino/plugins/HistosHelpers.h"
#include "DataFormats/Math/interface/PtEtaPhiMass.h"
#include "JMTucker/MFVNeutralinoFormats/interface/VertexAux.h"
#include "TLorentzVector.h"
#include "DataFormats/Math/interface/Point3D.h"

using namespace pt_helpers; // Newly defined file
using namespace eta_helpers;
using namespace pu_helpers;
using namespace hlt_trig_helpers;
using namespace corr_2d_helpers;
using namespace make_multi_dim_plot;
using namespace std;

// NOTE we had many histograms related to the b-jet triggers that were dropped at some point. If we need them again for future diagnostics, look through the changes in
// git diff -w 86b060eed6add63c29e9a207187e8facf007fbee 89eacba44ddc9ba1586906ef5a41abe76c40abd9 EventHistos.cc

class MFVEventHistos : public edm::EDAnalyzer {
 public:
  explicit MFVEventHistos(const edm::ParameterSet&);
  void analyze(const edm::Event&, const edm::EventSetup&);

 private:
  const edm::EDGetTokenT<MFVEvent> mevent_token;
  const edm::EDGetTokenT<double> weight_token;
  const edm::EDGetTokenT<MFVVertexAuxCollection> vertex_token;
  

  /*
  TH1F* h_w;
  TH1F* h_nsv;
  TH1F* h_ntrack_sv;
  TH1F* h_sum_ntrack_sv;
  TH1F* h_sum_noutseedtrack;
  TH1F* h_eventid;

  TH2F* h_gen_decay;
  TH1F* h_gen_flavor_code;
  TH1F* h_gen_leptons;
  TH1F* h_gen_electrons;
  TH1F* h_gen_muons;
  TH1F* h_gen_jets;
  TH1F* h_gen_daughters;
  TH1F* h_gen_daughter_id;
  // closest dR between reco lepton & gen lepton
  TH1F* h_gen_ele_closestdR;
  TH1F* h_gen_mu_closestdR;

  //the gen level leptons
  TH1F* h_gen_ele_pt;
  TH1F* h_gen_ele_dxy;
  TH1F* h_gen_ele_dxybs;
  TH2F* h_gen_ele_pt_vs_dxy;
  TH2F* h_gen_ele_pt_vs_dxybs;

  TH1F* h_gen_mu_pt;
  TH1F* h_gen_mu_dxy;
  TH1F* h_gen_mu_dxybs;
  TH2F* h_gen_mu_pt_vs_dxy;
  TH2F* h_gen_mu_pt_vs_dxybs;
  
  TH1F* h_nbquarks;
  TH1F* h_bquark_pt;
  TH1F* h_bquark_eta;
  TH1F* h_bquark_phi;
  TH1F* h_bquark_energy;
  TH1F* h_bquark_pairdphi;

  TH1F* h_minlspdist2d;
  TH1F* h_lspdist2d;
  TH1F* h_lspdist3d;
  TH1F* h_gen_bs2ddist;
  TH1F* h_llp_dphi;
  TH1F* h_nmatchjet_llp;
  TH1F* h_llp_pt_vecsum;

  TH2F* h_llp0pt_llp1pt;
  TH2F* h_decay_lsp0pt_lsp1pt;
  TH2F* h_decay_llp0_llp1_quark_sumpt;
  TH2F* h_sum_matched_jetpt_llp;

  */
  TH1F* h_hlt_bits;
  TH1F* h_l1_bits;
  /*

  TH1F* h_npu;

  TH1F* h_bsx;
  TH1F* h_bsy;
  TH1F* h_bsz;
  TH1F* h_bsphi;
  */

  TH1F* h_npv[hlt_trig_nentries];
  TH1F* h_pvx;
  TH1F* h_pvy;
  TH1F* h_pvxwide;
  TH1F* h_pvywide;
  TH1F* h_pvz;
  TH1F* h_pvcxx;
  TH1F* h_pvcxy;
  TH1F* h_pvcxz;
  TH1F* h_pvcyy;
  TH1F* h_pvcyz;
  TH1F* h_pvczz;
  TH1F* h_pvrho;
  TH1F* h_pvrhowide;
  TH1F* h_pvphi;
  TH1F* h_pvntracks;
  TH1F* h_pvscore;
  TH1F* h_pvsx;
  TH1F* h_pvsy;
  TH1F* h_pvsxwide;
  TH1F* h_pvsywide;
  TH1F* h_pvsz;
  TH1F* h_pvsrho;
  TH1F* h_pvsrhowide;
  TH1F* h_pvsphi;
  TH1F* h_pvsscore;
  TH1F* h_pvsdz;
  TH1F* h_pvsmindz;
  TH1F* h_pvsmaxdz;
  TH1F* h_pvsmindz_minscore;
  TH1F* h_pvsmaxdz_minscore;

  TH1F* h_njets[pu_num_regions];
  TH1F* h_njets20[pu_num_regions];
  static const int MAX_NJETS = 10;
  TH1F* h_jet_pt[MAX_NJETS+1][hlt_trig_nentries];
  TH1F* h_jet_eta[MAX_NJETS+1][hlt_trig_nentries];
  TH1F* h_jet_phi[MAX_NJETS+1][hlt_trig_nentries];
  TH1F* h_jet_nseedtrack[MAX_NJETS+1][hlt_trig_nentries];
  TH1F* h_jet_energy[hlt_trig_nentries];
  TH1F* h_jet_ht[hlt_trig_nentries];
  TH1F* h_jet_ht_30[hlt_trig_nentries];
  TH1F* h_jet_ht_40[hlt_trig_nentries];

  TH1F* h_jet_pairdphi[hlt_trig_nentries];
  TH1F* h_jet_pairdr[hlt_trig_nentries];
  TH1F* h_jetel_pairdphi;
  TH1F* h_jetel_pairdr;
  TH1F* h_jetmu_pairdphi;
  TH1F* h_jetmu_pairdr;
  
  /*
  TH1F* h_met;
  TH1F* h_metphi;
  TH1F* h_metnomu;
  TH1F* h_metnomuphi;
  */

  TH1F* h_nbtags[3][hlt_trig_nentries];
  TH2F* h_nbtags_v_bquark_code[3];
  TH1F* h_jet_bdisc_csv[hlt_trig_nentries];
  TH1F* h_jet_bdisc_deepcsv[hlt_trig_nentries];
  static const int MAX_NJETS_FOR_BDISC = 4;
  TH1F* h_jet_bdisc_deepflav[MAX_NJETS_FOR_BDISC+1][hlt_trig_nentries];
  TH2F* h_jet_bdisc_deepflav_v_bquark_code;
  TH1F* h_bjet_pt[hlt_trig_nentries];
  TH1F* h_bjet_eta[hlt_trig_nentries];
  TH1F* h_bjet_phi[hlt_trig_nentries];
  TH1F* h_bjet_energy[hlt_trig_nentries];
  TH1F* h_bjet_pairdphi[hlt_trig_nentries];
  /*


  TH1F* h_nmuons;
  TH1F* h_nelectrons;
  TH1F* h_nleptons;

  //this is a bit uneven due to considering different el/mu working points (not much focus on tight mu or loose el) 
  // 0: loose el,mu //  1: med el,mu // 2: tight el,mu // 3: tight el, med. mu // 4: tight el, loose mu // 5: med el, loose mu 
  TH1F* h_nleptons_pass_[6];
  TH1F* h_nmuons_[3];
  TH1F* h_nelectrons_[4];

  TH1F* h_muon_pt_[3];
  TH1F* h_muon_eta_[3];
  TH1F* h_muon_iso_[3];
  TH1F* h_muon_phi_[3];
  TH1F* h_muon_dxybs_[3];
  TH1F* h_muon_nsigmadxy_[3];
  TH1F* h_muon_dz_[3];
  TH1F* h_muon_npxhits_[3];
  TH1F* h_muon_nsthits_[3];
  TH1F* h_muon_nhits_[3];
  TH1F* h_muon_npxlayers_[3];
  TH1F* h_muon_nstlayers_[3];
  TH1F* h_muon_nlayers_[3];
  TH1F* h_electron_pt_[4];
  TH1F* h_electron_eta_[4];
  TH1F* h_electron_phi_[4];
  TH1F* h_electron_iso_[4];
  TH1F* h_electron_dxybs_[4];
  TH1F* h_electron_nsigmadxy_[4];
  TH1F* h_electron_dz_[4];
  TH1F* h_electron_dz_EB_[4];
  TH1F* h_electron_dz_EE_[4];
  TH1F* h_electron_npxhits_[4];
  TH1F* h_electron_nsthits_[4];
  TH1F* h_electron_nhits_[4];
  TH1F* h_electron_npxlayers_[4];
  TH1F* h_electron_nstlayers_[4];
  TH1F* h_electron_nlayers_[4];
  
  //leptons that pass selection : cutbasedID, iso, pt >= 20 GeV 
  TH1F* h_nselmu;
  TH1F* h_nselele;
  TH1F* h_nmu_nsigma;
  TH1F* h_nele_nsigma;
  TH1F* h_nleptons_nsigma;
  TH1F* h_nselmu_nsigma;
  TH1F* h_nselele_nsigma;
  TH1F* h_nselleptons_nsigma;

  TH2F* h_lepton_nsigma_v_pt;
  TH2F* h_sellepton_nsigma_v_pt;
  TH1F* h_selele_dxybs;
  TH1F* h_selmu_dxybs;
  TH1F* h_selele_dxyerr;
  TH1F* h_selmu_dxyerr;
  TH1F* h_selele_nsigmadxy;
  TH1F* h_selmu_nsigmadxy;
  TH1F* h_selele_pt;
  TH1F* h_selmu_pt;
  TH1F* h_selmu_absdz;
  TH1F* h_selele_absdz;

  // this is the dxy of the gen-matched reco leptons
  TH1F* h_genmatch_recomu_dBV;
  TH1F* h_genmatch_recoele_dBV;

  //the two highest pt leptons in the event
  TH2F* h_leadinglep_dxy_vs_pt;
  TH2F* h_subleadinglep_dxy_vs_pt;
  TH2F* h_leadinglep_sigmadxy_vs_pt;

  TH1F* h_genmatchmu_dBV;
  TH1F* h_genmatchele_dBV;
  TH1F* h_dau_genmu_dBV;
  TH1F* h_dau_genele_dBV;
  */

  // TH2F* h_vertex_seed_track_corr_2d[corr_2d_num_axes][corr_2d_num_axes];
  
  TH1F* h_n_vertex_seed_tracks[pu_num_regions];
  TH1F* h_vertex_seed_track_chi2dof[pu_num_regions];
  TH1F* h_vertex_seed_track_q[pu_num_regions];
  TH1F* h_vertex_seed_track_pt[pu_num_regions];
  // TH1F* h_vertex_seed_track_pt_barrel;
  // TH1F* h_vertex_seed_track_pt_endcap;
  TH1F* h_vertex_seed_track_p[pu_num_regions];
  TH1F* h_vertex_seed_track_eta;
  TH1F* h_vertex_seed_track_phi[pu_num_regions];
  TH2F* h_vertex_seed_track_phi_v_eta;
  TH1F* h_vertex_seed_track_dxy[pu_num_regions];
  TH1F* h_vertex_seed_track_dz[pu_num_regions];
  TH1F* h_vertex_seed_track_err_pt[pu_num_regions];
  TH1F* h_vertex_seed_track_err_eta[pu_num_regions];
  TH1F* h_vertex_seed_track_err_phi[pu_num_regions];
  TH1F* h_vertex_seed_track_err_dxy[pu_num_regions];
  TH1F* h_vertex_seed_track_rescale_err_dxy[pu_num_regions];
  TH1F* h_vertex_seed_track_err_dz[pu_num_regions];
  TH1F* h_vertex_seed_track_nsigmadxy[pu_num_regions];
  TH1F* h_vertex_seed_track_rescale_nsigmadxy[pu_num_regions];
  TH1F* h_vertex_seed_track_npxhits[eta_num_regions];
  TH1F* h_vertex_seed_track_nsthits[eta_num_regions];
  TH1F* h_vertex_seed_track_nhits[eta_num_regions];
  TH1F* h_vertex_seed_track_npxlayers[eta_num_regions];
  TH1F* h_vertex_seed_track_nstlayers[eta_num_regions];
  TH1F* h_vertex_seed_track_nlayers[eta_num_regions];

};

MFVEventHistos::MFVEventHistos(const edm::ParameterSet& cfg)
  : mevent_token(consumes<MFVEvent>(cfg.getParameter<edm::InputTag>("mevent_src"))),
    weight_token(consumes<double>(cfg.getParameter<edm::InputTag>("weight_src"))),
	vertex_token(consumes<MFVVertexAuxCollection>(cfg.getParameter<edm::InputTag>("vertex_src")))

{
  edm::Service<TFileService> fs;

  /*
  h_w = fs->make<TH1F>("h_w", ";event weight;events/0.1", 100, 0, 10);
  h_nsv = fs->make<TH1F>("h_nsv", ";# of raw secondary vertices;arb. units", 20, 0, 20);
  h_ntrack_sv = fs->make<TH1F>("h_ntrack_sv", ";ntrack/ raw secondary vertices;arb. units", 20, 0, 20);
  h_sum_ntrack_sv = fs->make<TH1F>("h_sum_ntrack_sv", ";sum of all in-vertex seed tracks;arb. units", 50, 0, 50);
  h_sum_noutseedtrack = fs->make<TH1F>("h_sum_noutseedtrack", ";sum of all out-vertex seed tracks;arb. units", 50, 0, 50);

  h_eventid = fs->make<TH1F>("h_eventid", ";eventid", 10000, 0, 10000);

  h_gen_decay = fs->make<TH2F>("h_gen_decay", "0-2=e,mu,tau, 3=h;decay code #0;decay code #1", 4, 0, 4, 4, 0, 4);
  h_gen_flavor_code = fs->make<TH1F>("h_gen_flavor_code", ";quark flavor composition;events", 3, 0, 3);
  h_gen_leptons = fs->make<TH1F>("h_gen_leptons", ";gen level leptons; events", 10, 0, 10);
  h_gen_electrons = fs->make<TH1F>("h_gen_electrons", ";gen level electrons; events", 10, 0, 10);
  h_gen_muons = fs->make<TH1F>("h_gen_muons", ";gen level muons; events", 10, 0, 10);
  h_gen_jets = fs->make<TH1F>("h_gen_jets", ";gen level jets; events", 10, 0, 10);
  h_gen_daughters = fs->make<TH1F>("h_gen_daughters", ";gen daughters; events", 10, 0, 10);
  h_gen_daughter_id = fs->make<TH1F>("h_gen_daughter_id", ";gen daughter id; events", 40, -20, 20);
  h_gen_ele_closestdR = fs->make<TH1F>("h_gen_ele_closestdR", ";dR between closest reco ele and gen ele; events", 200, 0, 0.2);
  h_gen_mu_closestdR = fs->make<TH1F>("h_gen_mu_closestdR", ";dR between closest reco mu and gen mu; events", 200, 0, 0.2);

  h_gen_ele_pt = fs->make<TH1F>("h_gen_ele_pt", ";gen level electron pT (GeV); events", 100, 0, 1000);
  h_gen_ele_dxy = fs->make<TH1F>("h_gen_ele_dxy", ";gen level electron dxy (cm); events", 100, 0, 0.2);
  h_gen_ele_dxybs = fs->make<TH1F>("h_gen_ele_dxybs", ";gen level electron dxy (cm) w.r.t. BS; events", 100, 0, 0.2);
  h_gen_ele_pt_vs_dxy = fs->make<TH2F>("h_gen_ele_pt_vs_dxy", ";ele p_{T} (GeV);ele dxy (cm)", 100, 0, 500, 100, 0, 0.2);
  h_gen_ele_pt_vs_dxybs = fs->make<TH2F>("h_gen_ele_pt_vs_dxybs", ";ele p_{T} (GeV);ele dxy (cm) w.r.t. BS", 100, 0, 500, 100, 0, 0.2);

  h_gen_mu_pt = fs->make<TH1F>("h_gen_mu_pt", ";gen level muon pT (GeV); events", 100, 0, 1000);
  h_gen_mu_dxy = fs->make<TH1F>("h_gen_mu_dxy", ";gen level muon dxy (cm); events", 100, 0, 0.2);
  h_gen_mu_dxybs = fs->make<TH1F>("h_gen_mu_dxybs", ";gen level muon dxy (cm) w.r.t. BS; events", 100, 0, 0.2);
  h_gen_mu_pt_vs_dxy = fs->make<TH2F>("h_gen_mu_pt_vs_dxy", ";mu p_{T} (GeV);mu dxy (cm)", 100, 0, 500, 100, 0, 0.2);
  h_gen_mu_pt_vs_dxybs = fs->make<TH2F>("h_gen_mu_pt_vs_dxybs", ";mu p_{T} (GeV);mu dxy (cm) w.r.t. BS", 100, 0, 500, 100, 0, 0.2);

  h_nbquarks = fs->make<TH1F>("h_nbquarks", ";# of bquarks;events", 20, 0, 20);
  h_bquark_pt = fs->make<TH1F>("h_bquark_pt", ";bquarks p_{T} (GeV);bquarks/10 GeV", 100, 0, 1000);
  h_bquark_eta = fs->make<TH1F>("h_bquark_eta", ";bquarks #eta (rad);bquarks/.08", 100, -4, 4);
  h_bquark_phi = fs->make<TH1F>("h_bquark_phi", ";bquarks #phi (rad);bquarks/.063", 100, -3.1416, 3.1416);
  h_bquark_energy = fs->make<TH1F>("h_bquark_energy", ";bquarks energy (GeV);bquarks/10 GeV", 100, 0, 1000);
  h_bquark_pairdphi = fs->make<TH1F>("h_bquark_pairdphi", ";bquark pair #Delta#phi (rad);bquark pairs/.063", 100, -3.1416, 3.1416);

  h_minlspdist2d = fs->make<TH1F>("h_minlspdist2d", ";min dist2d(gen vtx #i) (cm);events/0.1 mm", 200, 0, 2);
  h_lspdist2d = fs->make<TH1F>("h_lspdist2d", ";dist2d(gen vtx #0, #1) (cm);events/0.1 mm", 200, 0, 2);
  h_lspdist3d = fs->make<TH1F>("h_lspdist3d", ";dist3d(gen vtx #0, #1) (cm);events/0.1 mm", 200, 0, 2);
  h_gen_bs2ddist = fs->make<TH1F>("h_gen_bs2ddist", ";dist2d(gen vtx, beamspot) (cm);arb. units", 500, 0, 2.5);
  h_llp_dphi = fs->make<TH1F>("h_llp_dphi", ";delta #phi (rad); arb. unit", 100, -3.1416, 3.1416);
  h_nmatchjet_llp = fs->make<TH1F>("h_nmatchjet_llp", ";# matched jet/LLP; arb. unit", 10,0,10);
  h_llp_pt_vecsum = fs->make<TH1F>("h_llp_pt_vecsum", ";vector sum of LLP p_{T}; arb. unit", 100, 0, 1000);

  h_llp0pt_llp1pt = fs->make<TH2F>("h_llp0pt_llp1pt", ";max llp p_{T} (GeV);min llp p_{T} (GeV)", 300, 0, 3000, 300, 0, 3000);
  h_decay_lsp0pt_lsp1pt = fs->make<TH2F>("h_decay_lsp0pt_lsp1pt", ";max Neutralino p_{T} (GeV);min Neutralino p_{T} (GeV)", 300, 0, 3000, 300, 0, 3000);
  h_decay_llp0_llp1_quark_sumpt = fs->make<TH2F>("h_decay_llp0_llp1_quark_sumpt", ";max sum p_{T} of quarks from LLP (GeV);min sum p_{T} of quarks from LLP (GeV)", 100, 0, 1000, 100, 0, 1000);
  h_sum_matched_jetpt_llp = fs->make<TH2F>("h_sum_matched_jetpt_llp", ";max sum p_{T} of LLP-matched jets (GeV);min sum p_{T} of LLP-matched jets (GeV)", 100, 0, 1000, 100, 0, 1000);


  */
  h_hlt_bits = fs->make<TH1F>("h_hlt_bits", ";;events", 2*mfv::n_hlt_paths+1, 0, 2*mfv::n_hlt_paths+1);
  h_l1_bits  = fs->make<TH1F>("h_l1_bits",  ";;events", 2*mfv::n_l1_paths +1, 0, 2*mfv::n_l1_paths +1);

  h_hlt_bits->GetXaxis()->SetBinLabel(1, "nevents");
  for (int i = 0; i < mfv::n_hlt_paths; ++i) {
    h_hlt_bits->GetXaxis()->SetBinLabel(1+2*i+1, TString::Format("found %s", mfv::hlt_paths[i]));
    h_hlt_bits->GetXaxis()->SetBinLabel(1+2*i+2, TString::Format(" pass %s", mfv::hlt_paths[i]));
  }
  h_l1_bits->GetXaxis()->SetBinLabel(1, "nevents");
  for (int i = 0; i < mfv::n_l1_paths; ++i) {
    h_l1_bits->GetXaxis()->SetBinLabel(1+2*i+1, TString::Format("found %s", mfv::l1_paths[i]));
    h_l1_bits->GetXaxis()->SetBinLabel(1+2*i+2, TString::Format(" pass %s", mfv::l1_paths[i]));
  }
  /*

  h_npu = fs->make<TH1F>("h_npu", ";true nPU;events", 120, 0, 120);

  h_bsx = fs->make<TH1F>("h_bsx", ";beamspot x (cm);events/10 #mum", 200, -0.1, 0.1);
  h_bsy = fs->make<TH1F>("h_bsy", ";beamspot y (cm);events/10 #mum", 200, -0.1, 0.1);
  h_bsz = fs->make<TH1F>("h_bsz", ";beamspot z (cm);events/400 #mum", 200, -4, 4);
  h_bsphi = fs->make<TH1F>("h_bsphi", ";beamspot #phi (rad);events/.063", 100, -3.1416, 3.1416);
  */

  for (int i = 0; i < hlt_trig_nentries; ++i) {
    h_npv[i] = fs->make<TH1F>(TString::Format("h_npv%s", get_nth_hlt_tag(i).c_str()), TString::Format(";# of primary vertices%s;events", get_nth_hlt_axislabel(i).c_str()), 120, 0, 120);
  }
  h_pvx = fs->make<TH1F>("h_pvx", ";primary vertex x (cm);events/2 #mum", 200, -0.02, 0.02);
  h_pvy = fs->make<TH1F>("h_pvy", ";primary vertex y (cm);events/2 #mum", 200, -0.02, 0.02);
  h_pvxwide = fs->make<TH1F>("h_pvxwide", ";primary vertex x (cm);events/40 #mum", 50, -0.1, 0.1);
  h_pvywide = fs->make<TH1F>("h_pvywide", ";primary vertex y (cm);events/40 #mum", 50, -0.1, 0.1);
  h_pvz = fs->make<TH1F>("h_pvz", ";primary vertex z (cm);events/3.6 mm", 100, -18, 18);
  h_pvcxx = fs->make<TH1F>("h_pvcxx", ";primary vertex cxx;events", 100, 0, 5e-6);
  h_pvcyy = fs->make<TH1F>("h_pvcyy", ";primary vertex cyy;events", 100, 0, 5e-6);
  h_pvczz = fs->make<TH1F>("h_pvczz", ";primary vertex czz;events", 100, 0, 1e-5);
  h_pvcxy = fs->make<TH1F>("h_pvcxy", ";primary vertex cxy;events", 100, -1e-6, 1e-6);
  h_pvcxz = fs->make<TH1F>("h_pvcxz", ";primary vertex cxz;events", 100, -1e-6, 1e-6);
  h_pvcyz = fs->make<TH1F>("h_pvcyz", ";primary vertex cyz;events", 100, -1e-6, 1e-6);
  h_pvrho = fs->make<TH1F>("h_pvrho", ";primary vertex rho (cm);events/5 #mum", 40, 0, 0.02);
  h_pvrhowide = fs->make<TH1F>("h_pvrhowide", ";primary vertex rho (cm);events/10 #mum", 100, 0, 0.1);
  h_pvphi = fs->make<TH1F>("h_pvphi", ";primary vertex #phi (rad);events/.063", 100, -3.1416, 3.1416);
  h_pvntracks = fs->make<TH1F>("h_pvntracks", ";# of tracks in primary vertex;events/3", 100, 0, 300);
  h_pvscore = fs->make<TH1F>("h_pvscore", ";primary vertex #Sigma p_{T}^{2} (GeV^{2});events/10000 GeV^{2}", 100, 0, 1e6);
  h_pvsx = fs->make<TH1F>("h_pvsx", ";primary vertices x (cm);events/2 #mum", 200, -0.02, 0.02);
  h_pvsy = fs->make<TH1F>("h_pvsy", ";primary vertices y (cm);events/2 #mum", 200, -0.02, 0.02);
  h_pvsxwide = fs->make<TH1F>("h_pvsxwide", ";primary vertices x (cm);events/40 #mum", 50, -0.1, 0.1);
  h_pvsywide = fs->make<TH1F>("h_pvsywide", ";primary vertices y (cm);events/40 #mum", 50, -0.1, 0.1);
  h_pvsz = fs->make<TH1F>("h_pvsz", ";primary vertices z (cm);events/3.6 mm", 100, -18, 18);
  h_pvsrho = fs->make<TH1F>("h_pvsrho", ";primary vertices rho (cm);events/5 #mum", 40, 0, 0.02);
  h_pvsrhowide = fs->make<TH1F>("h_pvsrhowide", ";primary vertices rho (cm);events/10 #mum", 100, 0, 0.1);
  h_pvsphi = fs->make<TH1F>("h_pvsphi", ";primary vertices #phi (rad);events/.063", 100, -3.1416, 3.1416);
  h_pvsscore = fs->make<TH1F>("h_pvsscore", ";primary vertices #Sigma p_{T}^{2} (GeV^{2});events/10000 GeV^{2}", 100, 0, 1e6);
  h_pvsdz = fs->make<TH1F>("h_pvsdz", ";primary vertices pairs #delta z (cm);events/2 mm", 100, 0, 20);
  h_pvsmindz = fs->make<TH1F>("h_pvsmindz", ";min primary vertices pairs #delta z (cm);events/0.5 mm", 100, 0, 5);
  h_pvsmaxdz = fs->make<TH1F>("h_pvmaxdz", ";max primary vertices pairs #delta z (cm);events/2 mm", 100, 0, 20);
  h_pvsmindz_minscore = fs->make<TH1F>("h_pvmindz_minscore", ";min primary vertices pairs (with score req) #delta z (cm);events/1 mm", 100, 0, 10);
  h_pvsmaxdz_minscore = fs->make<TH1F>("h_pvmaxdz_minscore", ";max primary vertices pairs (with score req) #delta z (cm);events/1 mm", 100, 0, 10);

  for (int i = 0; i < pu_num_regions; ++i) {
    h_njets[i] = fs->make<TH1F>(TString::Format("h_njets%s", pu_region_tags[i]), TString::Format(";# of jets%s;events", get_nth_pu_axislabel(i).c_str()), 30, 0, 30);
    h_njets20[i] = fs->make<TH1F>(TString::Format("h_njets20%s", pu_region_tags[i]), TString::Format(";# of jets w. p_{T} > 20 GeV%s;events", get_nth_pu_axislabel(i).c_str()), 20, 0, 20);
  }

  for (int j = 0; j < hlt_trig_nentries; ++j) {
    for (int i = 0; i < MAX_NJETS+1; ++i) {
      TString ijet = i == MAX_NJETS ? TString("all") : TString::Format("%i", i);
      h_jet_pt[i][j] = fs->make<TH1F>(TString::Format("h_jet_pt_%s%s", ijet.Data(), get_nth_hlt_tag(j).c_str()), TString::Format(";p_{T} of jet #%s (GeV)%s;events/10 GeV", ijet.Data(), get_nth_hlt_axislabel(j).c_str()), 200, 0, 2000);
      h_jet_eta[i][j] = fs->make<TH1F>(TString::Format("h_jet_eta_%s%s", ijet.Data(), get_nth_hlt_tag(j).c_str()), TString::Format(";#eta of jet #%s%s;events/0.05", ijet.Data(), get_nth_hlt_axislabel(j).c_str()), 120, -3, 3);
      h_jet_phi[i][j] = fs->make<TH1F>(TString::Format("h_jet_phi_%s%s", ijet.Data(), get_nth_hlt_tag(j).c_str()), TString::Format(";#phi of jet #%s%s;events/0.063", ijet.Data(), get_nth_hlt_axislabel(j).c_str()), 100, -3.1416, 3.1416);
      h_jet_nseedtrack[i][j] = fs->make<TH1F>(TString::Format("h_jet_nseedtrack_%s%s", ijet.Data(), get_nth_hlt_tag(j).c_str()), TString::Format(";jet #%s number of seed tracks%s;arb. units", ijet.Data(), get_nth_hlt_axislabel(j).c_str()), 50, 0, 50);
    }
    h_jet_energy[j] = fs->make<TH1F>(TString::Format("h_jet_energy%s", get_nth_hlt_tag(j).c_str()), TString::Format(";jets energy (GeV)%s;jets/10 GeV", get_nth_hlt_axislabel(j).c_str()), 200, 0, 2000);
    h_jet_ht[j] = fs->make<TH1F>(TString::Format("h_jet_ht%s", get_nth_hlt_tag(j).c_str()), TString::Format(";H_{T} of jets (GeV)%s;events/25 GeV", get_nth_hlt_axislabel(j).c_str()), 200, 0, 5000);
    h_jet_ht_30[j] = fs->make<TH1F>(TString::Format("h_jet_ht_30%s", get_nth_hlt_tag(j).c_str()), TString::Format(";H_{T} of jets with p_{T} > 30 GeV%s;events/25 GeV", get_nth_hlt_axislabel(j).c_str()), 200, 0, 5000);
    h_jet_ht_40[j] = fs->make<TH1F>(TString::Format("h_jet_ht_40%s", get_nth_hlt_tag(j).c_str()), TString::Format(";H_{T} of jets with p_{T} > 40 GeV%s;events/25 GeV", get_nth_hlt_axislabel(j).c_str()), 200, 0, 5000);

    h_jet_pairdphi[j] = fs->make<TH1F>(TString::Format("h_jet_pairdphi%s", get_nth_hlt_tag(j).c_str()), TString::Format(";jet pair #Delta#phi (rad)%s;jet pairs/.063", get_nth_hlt_axislabel(j).c_str()), 100, -3.1416, 3.1416);
    h_jet_pairdr[j] = fs->make<TH1F>(TString::Format("h_jet_pairdr%s", get_nth_hlt_tag(j).c_str()), TString::Format(";jet pair #DeltaR (rad)%s;jet pairs/.063", get_nth_hlt_axislabel(j).c_str()), 100, 0, 6.3);
  }
  h_jetel_pairdphi = fs->make<TH1F>("h_jetel_pairdphi", ";jet electron pair #Delta#phi (rad);jetel pairs/.063", 100, -3.1416, 3.1416);
  h_jetel_pairdr = fs->make<TH1F>("h_jetel_pairdr", ";jet electron pair #DeltaR (rad);jetel pairs/.063", 100, 0, 6.3);
  h_jetmu_pairdphi = fs->make<TH1F>("h_jetmu_pairdphi", ";jet muon pair #Delta#phi (rad);jetmu pairs/.063", 100, -3.1416, 3.1416);
  h_jetmu_pairdr = fs->make<TH1F>("h_jetmu_pairdr", ";jet muon pair #DeltaR (rad);jetmu pairs/.063", 100, 0, 6.3);

  // pT filtering
  const std::string seed_track_pt_tag = filter_seed_tracks_w_low_pt ? pt_region_tags[int(pt_keep)] : "";
  /*
  for (int i=0; i < corr_2d_num_axes; ++i) {
    for (int j=0; j < corr_2d_num_axes; ++j) {
      h_vertex_seed_track_corr_2d[i][j] = fs->make<TH2F>(TString::Format("h_vertex_seed_track_corr_2d%s_vs%s%s", corr_2d_tags[i], corr_2d_tags[j], seed_track_pt_tag.c_str()), TString::Format(";all seed track %s;all seed track %s", corr_2d_ax_labels[i], corr_2d_ax_labels[j]), corr_2d_bins[i][0], corr_2d_bins[i][1], corr_2d_bins[i][2], corr_2d_bins[j][0], corr_2d_bins[j][1], corr_2d_bins[j][2]);
    }
  }
  */
  h_vertex_seed_track_eta = fs->make<TH1F>(TString::Format("h_vertex_seed_track_eta%s", seed_track_pt_tag.c_str()), ";all seed track #eta;tracks/0.052", 100, -2.6, 2.6);
  for (int i = 0; i < pu_num_regions; ++i) {
    h_n_vertex_seed_tracks[i] = fs->make<TH1F>(TString::Format("h_n_vertex_seed_tracks%s", pu_region_tags[i]), TString::Format(";# all seed tracks%s;events", get_nth_pu_axislabel(i).c_str()), 100, 0, 100);
    h_vertex_seed_track_chi2dof[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_chi2dof%s", pu_region_tags[i]), TString::Format(";all seed track #chi^{2}/dof%s;tracks/1", get_nth_pu_axislabel(i).c_str()), 10, 0, 10);
    h_vertex_seed_track_q[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_q%s", pu_region_tags[i]), TString::Format(";all seed track charge%s;tracks", get_nth_pu_axislabel(i).c_str()), 3, -1, 2);
    h_vertex_seed_track_pt[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_pt%s", pu_region_tags[i]), TString::Format(";all seed track p_{T} (GeV)%s;tracks/GeV", get_nth_pu_axislabel(i).c_str()), 600, 0, 300);
    h_vertex_seed_track_p[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_p%s", pu_region_tags[i]), TString::Format(";all seed track p (GeV)%s;tracks/GeV", get_nth_pu_axislabel(i).c_str()), 300, 0, 300);
    h_vertex_seed_track_phi[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_phi%s", pu_region_tags[i]), TString::Format(";all seed track #phi%s;tracks/0.063", get_nth_pu_axislabel(i).c_str()), 100, -3.15, 3.15);
    h_vertex_seed_track_dxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_dxy%s", pu_region_tags[i]), TString::Format(";all seed track dxy (cm)%s;tracks/10 #mum", get_nth_pu_axislabel(i).c_str()), 500, -0.5, 0.5);
    h_vertex_seed_track_dz[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_dz%s", pu_region_tags[i]), TString::Format(";all seed track dz (cm)%s;tracks/10 #mum", get_nth_pu_axislabel(i).c_str()), 400, -0.2, 0.2);
    h_vertex_seed_track_err_pt[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_pt%s", pu_region_tags[i]), TString::Format(";all seed track #sigma(p_{T})/p_{T} (GeV)%s;tracks/0.005", get_nth_pu_axislabel(i).c_str()), 100, 0, 0.5);
    h_vertex_seed_track_err_eta[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_eta%s", pu_region_tags[i]), TString::Format(";all seed track #sigma(#eta)%s;tracks/5e-5", get_nth_pu_axislabel(i).c_str()), 100, 0, 0.005);
    h_vertex_seed_track_err_phi[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_phi%s", pu_region_tags[i]), TString::Format(";all seed track #sigma(#phi)%s;tracks/5e-5", get_nth_pu_axislabel(i).c_str()), 100, 0, 0.005);
    h_vertex_seed_track_err_dxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_dxy%s", pu_region_tags[i]), TString::Format(";all seed track #sigma(dxy) (cm)%s;tracks/3 #mum", get_nth_pu_axislabel(i).c_str()), 100, 0, 0.03);
    h_vertex_seed_track_rescale_err_dxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_rescale_err_dxy%s", pu_region_tags[i]), TString::Format(";all seed track rescaled #sigma(dxy) (cm)%s;tracks/3 #mum", get_nth_pu_axislabel(i).c_str()), 100, 0, 0.03);
    h_vertex_seed_track_err_dz[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_dz%s", pu_region_tags[i]), TString::Format(";all seed track #sigma(dz) (cm)%s;tracks/15 #mum", get_nth_pu_axislabel(i).c_str()), 100, 0, 0.15);
    h_vertex_seed_track_nsigmadxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_nsigmadxy%s", pu_region_tags[i]), TString::Format(";all seed track n#sigma(dxy)%s;tracks/arb. units", get_nth_pu_axislabel(i).c_str()), 400, -100, 100);
    h_vertex_seed_track_rescale_nsigmadxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_rescale_nsigmadxy%s", pu_region_tags[i]), TString::Format(";all seed track rescaled n#sigma(dxy)%s;tracks/arb. units", get_nth_pu_axislabel(i).c_str()), 400, -100, 100);
    /*
    h_n_vertex_seed_tracks[i] = fs->make<TH1F>(TString::Format("h_n_vertex_seed_tracks%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s # all seed tracks;events", eta_region_names[i]), 100, 0, 100);
    h_vertex_seed_track_chi2dof[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_chi2dof%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #chi^{2}/dof;tracks/1", eta_region_names[i]), 10, 0, 10);
    h_vertex_seed_track_q[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_q%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track charge;tracks", eta_region_names[i]), 3, -1, 2);
    h_vertex_seed_track_pt[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_pt%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track p_{T} (GeV);tracks/GeV", eta_region_names[i]), 600, 0, 300);
    h_vertex_seed_track_p[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_p%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track p (GeV);tracks/GeV", eta_region_names[i]), 300, 0, 300);
    h_vertex_seed_track_phi[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_phi%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #phi;tracks/0.063", eta_region_names[i]), 100, -3.15, 3.15);
    h_vertex_seed_track_dxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_dxy%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track dxy (cm);tracks/10 #mum", eta_region_names[i]), 500, -0.5, 0.5);
    h_vertex_seed_track_dz[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_dz%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track dz (cm);tracks/10 #mum", eta_region_names[i]), 400, -0.2, 0.2);
    h_vertex_seed_track_err_pt[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_pt%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #sigma(p_{T})/p_{T} (GeV);tracks/0.005", eta_region_names[i]), 100, 0, 0.5);
    h_vertex_seed_track_err_eta[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_eta%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #sigma(#eta);tracks/5e-5", eta_region_names[i]), 100, 0, 0.005);
    h_vertex_seed_track_err_phi[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_phi%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #sigma(#phi);tracks/5e-5", eta_region_names[i]), 100, 0, 0.005);
    h_vertex_seed_track_err_dxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_dxy%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #sigma(dxy) (cm);tracks/3 #mum", eta_region_names[i]), 100, 0, 0.03);
    h_vertex_seed_track_rescale_err_dxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_rescale_err_dxy%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track rescaled #sigma(dxy) (cm);tracks/3 #mum", eta_region_names[i]), 100, 0, 0.03);
    h_vertex_seed_track_err_dz[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_err_dz%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track #sigma(dz) (cm);tracks/15 #mum", eta_region_names[i]), 100, 0, 0.15);
    h_vertex_seed_track_nsigmadxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_nsigmadxy%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track n#sigma(dxy);tracks/arb. units", eta_region_names[i]), 400, -100, 100);
    h_vertex_seed_track_rescale_nsigmadxy[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_rescale_nsigmadxy%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track rescaled n#sigma(dxy);tracks/arb. units", eta_region_names[i]), 400, -100, 100);
    */
  }
  for (int i = 0; i < eta_num_regions; ++i) {
    h_vertex_seed_track_npxhits[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_npxhits%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track # pixel hits;tracks", eta_region_names[i]), 10, 0, 10);
    h_vertex_seed_track_nsthits[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_nsthits%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track # strip hits;tracks", eta_region_names[i]), 50, 0, 50);
    h_vertex_seed_track_nhits[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_nhits%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track # hits;tracks", eta_region_names[i]), 60, 0, 60);
    h_vertex_seed_track_npxlayers[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_npxlayers%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track # pixel layers;tracks", eta_region_names[i]), 10, 0, 10);
    h_vertex_seed_track_nstlayers[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_nstlayers%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track # strip layers;tracks", eta_region_names[i]), 20, 0, 20);
    h_vertex_seed_track_nlayers[i] = fs->make<TH1F>(TString::Format("h_vertex_seed_track_nlayers%s%s", eta_region_tags[i], seed_track_pt_tag.c_str()), TString::Format(";%s all seed track # layers;tracks", eta_region_names[i]), 30, 0, 30);
  }
  // h_vertex_seed_track_pt_barrel = fs->make<TH1F>("h_vertex_seed_track_pt_barrel", ";all seed track p_{T} (GeV) barrel;tracks/GeV", 300, 0, 300);
  // h_vertex_seed_track_pt_endcap = fs->make<TH1F>("h_vertex_seed_track_pt_endcap", ";all seed track p_{T} (GeV) endcap;tracks/GeV", 300, 0, 300);
  h_vertex_seed_track_phi_v_eta = fs->make<TH2F>(TString::Format("h_vertex_seed_track_phi_v_eta%s", seed_track_pt_tag.c_str()), ";all seed track #eta;all seed track #phi", 26, -2.6, 2.6, 24, -M_PI, M_PI);

  /*
  h_met = fs->make<TH1F>("h_met", ";MET (GeV);events/5 GeV", 500, 0, 2500);
  h_metphi = fs->make<TH1F>("h_metphi", ";MET #phi (rad);events/.063", 100, -3.1416, 3.1416);
  h_metnomu = fs->make<TH1F>("h_metnomu", ";METNoMu (GeV);events/5 GeV", 500, 0, 2500);
  h_metnomuphi = fs->make<TH1F>("h_metnomuphi", ";METNoMu #phi (rad);events/.063", 100, -3.1416, 3.1416);
  */

  const char* lmt_ex[3] = {"loose", "medium", "tight"};
  for (int j = 0; j < hlt_trig_nentries; ++j) {
    for (int i = 0; i < 3; ++i) {
      h_nbtags[i][j] = fs->make<TH1F>(TString::Format("h_nbtags_%i%s", i, get_nth_hlt_tag(j).c_str()), TString::Format(";# of %s b tags%s;events", lmt_ex[i], get_nth_hlt_axislabel(j).c_str()), 10, 0, 10);
      if (j==0) {
        h_nbtags_v_bquark_code[i] = fs->make<TH2F>(TString::Format("h_nbtags_v_bquark_code_%i", i), TString::Format(";bquark code;# of %s b tags", lmt_ex[i]), 3, 0, 3, 3, 0, 3);
      }
    }
    h_jet_bdisc_csv[j] = fs->make<TH1F>(TString::Format("h_jet_bdisc_csv%s", get_nth_hlt_tag(j).c_str()), TString::Format(";jets' csv score%s;jets/0.02", get_nth_hlt_axislabel(j).c_str()), 51, 0, 1.02);
    h_jet_bdisc_deepcsv[j] = fs->make<TH1F>(TString::Format("h_jet_bdisc_deepcsv%s", get_nth_hlt_tag(j).c_str()), TString::Format(";jets' deepcsv score%s;jets/0.02", get_nth_hlt_axislabel(j).c_str()), 51, 0, 1.02);
    for (int i = 0; i < MAX_NJETS_FOR_BDISC+1; ++i) {
      TString ijet = i == MAX_NJETS_FOR_BDISC ? TString("all") : TString::Format("%i", i);
      h_jet_bdisc_deepflav[i][j] = fs->make<TH1F>(TString::Format("h_jet_bdisc_deepflav_%s%s", ijet.Data(), get_nth_hlt_tag(j).c_str()), TString::Format(";deepflavour score of jet #%s%s;jets/0.02", ijet.Data(), get_nth_hlt_axislabel(j).c_str()), 51, 0, 1.02);
    }
    //h_jet_bdisc_deepflav = fs->make<TH1F>("h_jet_bdisc_deepflav", ";jets' deepflavour score;jets/0.02", 51, 0, 1.02);
    h_bjet_pt[j] = fs->make<TH1F>(TString::Format("h_bjet_pt%s", get_nth_hlt_tag(j).c_str()), TString::Format(";bjets p_{T} (GeV)%s;bjets/10 GeV", get_nth_hlt_axislabel(j).c_str()), 150, 0, 1500);
    h_bjet_eta[j] = fs->make<TH1F>(TString::Format("h_bjet_eta%s", get_nth_hlt_tag(j).c_str()), TString::Format(";bjets #eta (rad)%s;bjets/.05", get_nth_hlt_axislabel(j).c_str()), 120, -3, 3);
    h_bjet_phi[j] = fs->make<TH1F>(TString::Format("h_bjet_phi%s", get_nth_hlt_tag(j).c_str()), TString::Format(";bjets #phi (rad)%s;bjets/.063", get_nth_hlt_axislabel(j).c_str()), 100, -3.1416, 3.1416);
    h_bjet_energy[j] = fs->make<TH1F>(TString::Format("h_bjet_energy%s", get_nth_hlt_tag(j).c_str()), TString::Format(";bjets E (GeV)%s;bjets/10 GeV", get_nth_hlt_axislabel(j).c_str()), 150, 0, 1500);
    h_bjet_pairdphi[j] = fs->make<TH1F>(TString::Format("h_bjet_pairdphi%s", get_nth_hlt_tag(j).c_str()), TString::Format(";bjet pair #Delta#phi (rad)%s;bjet pairs/.063", get_nth_hlt_axislabel(j).c_str()), 100, -3.1416, 3.1416);
  }
  h_jet_bdisc_deepflav_v_bquark_code = fs->make<TH2F>("h_jet_bdisc_deepflav_v_bquark_code", ";b quark code;jets' b discriminator", 3, 0, 3, 51, 0, 1.02);
  /*

  //lepton histos
  h_nmuons = fs->make<TH1F>("h_nmuons", ";# of muons;events", 10, 0, 10);
  h_nelectrons = fs->make<TH1F>("h_nelectrons", ";# of electrons;events", 10, 0, 10);
  h_nleptons = fs->make<TH1F>("h_nleptons", ";# of leptons;events", 10, 0, 10);
  h_nselmu = fs->make<TH1F>("h_nselmu", "; # of med. mu that pass iso and pt >= 20GeV", 10, 0, 10);
  h_nselele = fs->make<TH1F>("h_nselele", "; # of tight ele w pt >= 20 GeV", 10, 0, 10);

  h_nselmu_nsigma = fs->make<TH1F>("h_nselmu_nsigma", "; # of med. mu that pass iso, pt >= 20GeV, and nsigmadxy > 3", 10, 0, 10);
  h_nselele_nsigma = fs->make<TH1F>("h_nselele_nsigma", "; # of tight ele w pt >= 20 GeV and nsigmadxy > 3", 10, 0, 10);
  h_nselleptons_nsigma = fs->make<TH1F>("h_nselleptons_nsigma", ";# of sel leptons w nsigmadxy > 3;events", 10, 0, 10);

  h_nmu_nsigma = fs->make<TH1F>("h_nselmu_nsigma", "; # of mu w nsigmadxy > 3", 10, 0, 10);
  h_nele_nsigma = fs->make<TH1F>("h_nselele_nsigma", "; # of ele w nsigmadxy > 3", 10, 0, 10);
  h_nleptons_nsigma = fs->make<TH1F>("h_nleptons_nsigma", ";# of leptons w nsigmadxy > 3;events", 10, 0, 10);
  h_lepton_nsigma_v_pt = fs->make<TH2F>("h_lepton_nsigma_v_pt", ";lepton dxy significance;lepton pt", 20, 0, 20, 200, 0, 200);

  h_leadinglep_dxy_vs_pt = fs->make<TH2F>("h_leadinglep_dxy_vs_pt", ";leading lepton pt; leading lepton dxy", 200, 50, 2000, 200, 0, 0.2);
  h_subleadinglep_dxy_vs_pt = fs->make<TH2F>("h_subleadinglep_dxy_vs_pt", ";subleading lepton pt; subleading lepton dxy", 200, 50, 2000, 200, 0, 0.2);
  h_leadinglep_sigmadxy_vs_pt = fs->make<TH2F>("h_leadinglep_sigmadxy_vs_pt", ";leading lepton pt; leading lepton sigmadxy", 200, 50, 2000, 200, 0, 100);

  h_selele_dxybs = fs->make<TH1F>("h_selele_dxybs", "; absdxybs of tight electron w/ pt >= 50 GeV", 400, 0, 0.5);
  h_selmu_dxybs = fs->make<TH1F>("h_selmu_dxybs", "; absdxybs of med muon w/ pt >= 50 GeV", 400, 0, 0.5);
  h_selele_dxyerr = fs->make<TH1F>("h_selele_dxyerr", "; dxy uncert. of tight electron w/ pt >= 20 GeV", 400, 0, 0.2);
  h_selmu_dxyerr = fs->make<TH1F>("h_selmu_dxyerr", "; dxy uncert. of med muon w/ pt >= 20 GeV", 400, 0, 0.2);
  h_selele_nsigmadxy = fs->make<TH1F>("h_selele_nsigmadxy", "; nsigmadxy of tight electron w/ pt >= 20 GeV", 100, 0, 50);
  h_selmu_nsigmadxy = fs->make<TH1F>("h_selmu_nsigmadxy", "; nsigmadxy of med muon w/ pt >= 20 GeV", 100, 0, 50);
  h_selele_pt = fs->make<TH1F>("h_selele_pt", "; pt of tight electron w/ pt >= 20 GeV", 200, 0, 1000);
  h_selmu_pt = fs->make<TH1F>("h_selmu_pt", "; pt of med muon w/ pt >= 20 GeV & iso", 200, 0, 1000);
  h_selele_absdz = fs->make<TH1F>("h_selele_absdz", "; abs dz of tight electron w/ pt >= 20 GeV", 200, 0, 2.0);
  h_selmu_absdz = fs->make<TH1F>("h_selmu_absdz", "; abs dz of med muon w/ pt >= 20 GeV & iso", 200, 0, 2.0);
  h_sellepton_nsigma_v_pt = fs->make<TH2F>("h_sellepton_nsigma_v_pt", ";sellepton dxy significance;sellepton pt", 20, 0, 20, 200, 0, 200);

  //only fill histo if there is a gen level mu/ele
  h_genmatch_recomu_dBV = fs->make<TH1F>("h_genmatch_recomu_dBV", "; gen-matched muon dBV", 400, 0, 2);
  h_genmatch_recoele_dBV = fs->make<TH1F>("h_genmatch_recoele_dBV", "; gen-matched ele dBV", 400, 0, 2);

  //need to actually plot the gen lepton dBV when there is a match
  h_genmatchmu_dBV = fs->make<TH1F>("h_genmatchmu_dBV", "; gen-matched genmu dBV", 400, 0, 2);
  h_genmatchele_dBV = fs->make<TH1F>("h_genmatchele_dBV", "; gen-matched genele dBV", 400, 0, 2);
  h_dau_genmu_dBV = fs->make<TH1F>("h_dau_genmu_dBV", "; gendau muon dBV", 400, 0, 2);
  h_dau_genele_dBV = fs->make<TH1F>("h_dau_genele_dBV", "; gendau ele dBV", 400, 0, 2);

  const char* ele_ex[4] = {"veto", "loose", "medium", "tight"};
  for (int i = 0; i< 4; ++i) {
    h_nelectrons_[i] = fs->make<TH1F>(TString::Format("h_nelectrons_%s", ele_ex[i]), TString::Format(";# of %s electrons;events", ele_ex[i]), 10, 0, 10);
    h_electron_pt_[i] = fs->make<TH1F>(TString::Format("h_electron_pt_%s", ele_ex[i]), TString::Format(";pt of %s electrons;electron/5 GeV", ele_ex[i]), 200, 0, 1000);
    h_electron_eta_[i] = fs->make<TH1F>(TString::Format("h_electron_eta_%s", ele_ex[i]), TString::Format(";%s electron #eta (rad);electron/.104", ele_ex[i]), 50, -2.6, 2.6);
    h_electron_phi_[i] = fs->make<TH1F>(TString::Format("h_electron_phi_%s", ele_ex[i]), TString::Format( ";%s electron #phi (rad);electron/.126", ele_ex[i]),  50, -3.1416, 3.1416);
    h_electron_iso_[i] = fs->make<TH1F>(TString::Format("h_electron_iso_%s", ele_ex[i]), TString::Format(";%s electron iso;electron/.04", ele_ex[i]), 200, 0, 2.0);
    h_electron_dxybs_[i] = fs->make<TH1F>(TString::Format("h_electron_absdxybs_%s", ele_ex[i]), TString::Format(";absdxybs of %s electrons;electron/50 #mum", ele_ex[i]), 400, 0, 1.0);
    h_electron_nsigmadxy_[i] = fs->make<TH1F>(TString::Format("h_electron_nsigmadxy_%s", ele_ex[i]), TString::Format(";%s muon n#sigma(dxy);arb. units", ele_ex[i]), 400, -60, 60);
    h_electron_dz_[i] = fs->make<TH1F>(TString::Format("h_electron_dz_%s", ele_ex[i]), TString::Format(";dz of %s electrons;electron/50 #mum", ele_ex[i]), 400, -2.0, 2.0);
    h_electron_dz_EB_[i] = fs->make<TH1F>(TString::Format("h_electron_dz_EB_%s", ele_ex[i]), TString::Format(";dz of %s EB electrons;electron/50 #mum", ele_ex[i]), 400, -2.0, 2.0);
    h_electron_dz_EE_[i] = fs->make<TH1F>(TString::Format("h_electron_dz_EE_%s", ele_ex[i]), TString::Format(";dz of %s EE electrons;electron/50 #mum", ele_ex[i]), 400, -2.0, 2.0);
    h_electron_npxhits_[i] = fs->make<TH1F>(TString::Format("h_electron_npxhits_%s", ele_ex[i]), TString::Format("; %s electron # pixel hits;tracks", ele_ex[i]), 10, 0, 10);
    h_electron_nsthits_[i] = fs->make<TH1F>(TString::Format("h_electron_nsthits_%s", ele_ex[i]), TString::Format("; %s electron # strip hits;tracks", ele_ex[i]), 50, 0, 50);
    h_electron_nhits_[i] = fs->make<TH1F>(TString::Format("h_electron_nhits_%s", ele_ex[i]), TString::Format("; %s electron # hits;tracks", ele_ex[i]), 60, 0, 60);
    h_electron_npxlayers_[i] = fs->make<TH1F>(TString::Format("h_electron_npxlayers_%s", ele_ex[i]), TString::Format(";%s electron # pixel layers;tracks", ele_ex[i]), 10, 0, 10);
    h_electron_nstlayers_[i] = fs->make<TH1F>(TString::Format("h_electron_nstlayers_%s", ele_ex[i]), TString::Format(";%s electron # strip layers;tracks", ele_ex[i]), 20, 0, 20);
    h_electron_nlayers_[i] = fs->make<TH1F>(TString::Format("h_electron_nlayers_%s", ele_ex[i]), TString::Format("; %s electron # layers;tracks", ele_ex[i]), 30, 0, 30);
  }
    
  const char* mu_ex[3] = {"loose", "medium", "tight"};
  for (int i = 0; i < 3; ++i) {
    h_nmuons_[i] = fs->make<TH1F>(TString::Format("h_nmuons_%s", mu_ex[i]), TString::Format(";# of %s muons;events", mu_ex[i]), 10, 0, 10);
    h_muon_pt_[i] = fs->make<TH1F>(TString::Format("h_muon_pt_%s", mu_ex[i]), TString::Format(";pt of %s muons;muon/5 GeV", mu_ex[i]), 200, 0, 1000);
    h_muon_eta_[i] = fs->make<TH1F>(TString::Format("h_muon_eta_%s", mu_ex[i]), TString::Format("; %s muon #eta (rad);muon/.104", mu_ex[i]), 50, -2.6, 2.6);
    h_muon_phi_[i] = fs->make<TH1F>(TString::Format("h_muon_phi_%s", mu_ex[i]), TString::Format("; %s muon #phi (rad);muon/.126", mu_ex[i]), 50, -3.1416, 3.1416);
    h_muon_iso_[i] = fs->make<TH1F>(TString::Format("h_muon_iso_%s", mu_ex[i]), TString::Format(";%s muon iso;muon/.04", mu_ex[i]), 200, 0, 2.0);
    h_muon_dxybs_[i] = fs->make<TH1F>(TString::Format("h_muon_absdxybs_%s", mu_ex[i]), TString::Format(";absdxybs of %s muons;muon/50 #mum", mu_ex[i]), 400, 0, 1.0);
    h_muon_nsigmadxy_[i] = fs->make<TH1F>(TString::Format("h_muon_nsigmadxy_%s", mu_ex[i]), TString::Format(";%s muon n#sigma(dxy);arb. units", mu_ex[i]), 400, -60, 60);
    h_muon_dz_[i] = fs->make<TH1F>(TString::Format("h_muon_dz_%s", mu_ex[i]), TString::Format(";dz of %s muons;muon/50 #mum", mu_ex[i]), 400, -2.0, 2.0);
    h_muon_npxhits_[i] = fs->make<TH1F>(TString::Format("h_muon_npxhits_%s", mu_ex[i]), TString::Format("; %s muon # pixel hits;tracks", mu_ex[i]), 10, 0, 10);
    h_muon_nsthits_[i] = fs->make<TH1F>(TString::Format("h_muon_nsthits_%s", mu_ex[i]), TString::Format("; %s muon # strip hits;tracks", mu_ex[i]), 50, 0, 50);
    h_muon_nhits_[i] = fs->make<TH1F>(TString::Format("h_muon_nhits_%s", mu_ex[i]), TString::Format("; %s muon # hits;tracks", mu_ex[i]),  60, 0, 60);
    h_muon_npxlayers_[i] = fs->make<TH1F>(TString::Format("h_muon_npxlayers_%s", mu_ex[i]), TString::Format("; %s muon # pixel layers;tracks", mu_ex[i]), 10, 0, 10);
    h_muon_nstlayers_[i] = fs->make<TH1F>(TString::Format("h_muon_nstlayers_%s", mu_ex[i]), TString::Format("; %s muon # strip layers;tracks", mu_ex[i]), 20, 0, 20);
    h_muon_nlayers_[i] = fs->make<TH1F>(TString::Format("h_muon_nlayers_%s", mu_ex[i]), TString::Format("; %s muon # layers;tracks", mu_ex[i]), 30, 0, 30);
  }

    
  //  for nsel leptons; as stated above 
  const char* sel_ex[6] = {"loose_emu", "med_emu", "tight_emu", "tight_e_med_mu", "tight_e_loose_mu", "med_e_loose_mu"};
  for (int i = 0; i < 6; ++i) {
    h_nleptons_pass_[i] = fs->make<TH1F>(TString::Format("h_nleptons_pass_%s", sel_ex[i]), TString::Format(";# of %s;events", sel_ex[i]), 10, 0, 10);
  }
  */
}

void MFVEventHistos::analyze(const edm::Event& event, const edm::EventSetup&) {
  edm::Handle<MFVEvent> mevent;
  event.getByToken(mevent_token, mevent);

  edm::Handle<MFVVertexAuxCollection> auxes;
  event.getByToken(vertex_token, auxes);
  const int nsv = int(auxes->size());

  edm::Handle<double> weight;
  event.getByToken(weight_token, weight);
  const double w = *weight;
  /*
  h_w->Fill(w);
  h_nsv->Fill(nsv, w);
  h_eventid->Fill(event.id().event());
  
  //////////////////////////////////////////////////////////////////////////////
  h_gen_decay->Fill(mevent->gen_decay_type[0], mevent->gen_decay_type[1], w);
  h_gen_flavor_code->Fill(mevent->gen_flavor_code, w);
  
  const size_t ngenlep = mevent->gen_leptons.size();
  h_gen_leptons->Fill(ngenlep, w);

 const size_t ngenele = mevent->gen_electrons.size();
  h_gen_electrons->Fill(ngenele, w);

  int ecounter = 0;
  for (auto ele : mevent->gen_electrons) {
    h_gen_ele_pt->Fill(ele.Pt(), w);
    h_gen_ele_dxy->Fill(mevent->gen_ele_dxy[ecounter], w);
    h_gen_ele_pt_vs_dxy->Fill(ele.Pt(), mevent->gen_ele_dxy[ecounter], w);

    h_gen_ele_dxybs->Fill(mevent->gen_ele_dxybs[ecounter], w);
    h_gen_ele_pt_vs_dxybs->Fill(ele.Pt(), mevent->gen_ele_dxybs[ecounter], w);
    ecounter +=1;
  }

  const size_t ngenmu = mevent->gen_muons.size();
  h_gen_muons->Fill(ngenmu, w);
 
  int mcounter = 0;
  for (auto mu : mevent->gen_muons) {
    h_gen_mu_pt->Fill(mu.Pt(), w);
    h_gen_mu_dxy->Fill(mevent->gen_mu_dxy[mcounter], w);
    h_gen_mu_pt_vs_dxy->Fill(mu.Pt(), mevent->gen_mu_dxy[mcounter], w);

    h_gen_mu_dxybs->Fill(mevent->gen_mu_dxybs[mcounter], w);
    h_gen_mu_pt_vs_dxybs->Fill(mu.Pt(), mevent->gen_mu_dxybs[mcounter], w);
    mcounter +=1;
  }

  const size_t ngenjet = mevent->gen_jets.size();
  h_gen_jets->Fill(ngenjet, w);
  

  const size_t ngendaughter = mevent->gen_daughters.size();
  h_gen_daughters->Fill(ngendaughter, w);
  for (size_t i = 0; i < ngendaughter; ++i) {
    h_gen_daughter_id->Fill(mevent->gen_daughter_id[i], w);

    if (abs(mevent->gen_daughter_id[i]) == 11) {
      double gd_eta = mevent->gen_daughters[i].Eta();
      double gd_phi = mevent->gen_daughters[i].Phi();

      std::vector<double> mindR2;
      for (int ie=0; ie<mevent->nelectrons(); ++ie){
        double dR2 = reco::deltaR2(mevent->nth_ele_eta(ie), mevent->nth_ele_phi(ie), gd_eta, gd_phi);
        mindR2.push_back(dR2);
      }
      if (mevent->nelectrons() !=0)
        h_gen_ele_closestdR->Fill(*min_element(mindR2.begin(), mindR2.end()), w);
    }

    else if (abs(mevent->gen_daughter_id[i]) == 13 ) {
      double gd_eta = mevent->gen_daughters[i].Eta();
      double gd_phi = mevent->gen_daughters[i].Phi();
      std::vector<double> mindR2;
      for (int im=0; im<mevent->nmuons(); ++im){
        double dR2 = reco::deltaR2(mevent->nth_mu_eta(im), mevent->nth_mu_phi(im), gd_eta, gd_phi);
        mindR2.push_back(dR2);
      }
      if (mevent->nmuons() !=0)
        h_gen_mu_closestdR->Fill(*min_element(mindR2.begin(), mindR2.end()), w);
    }
  }

  const size_t nbquarks = mevent->gen_bquarks.size();
  h_nbquarks->Fill(nbquarks, w);
  for (size_t i = 0; i < nbquarks; ++i) {
    h_bquark_pt->Fill(mevent->gen_bquarks[i].Pt(), w);
    h_bquark_eta->Fill(mevent->gen_bquarks[i].Eta(), w);
    h_bquark_phi->Fill(mevent->gen_bquarks[i].Phi(), w);
    h_bquark_energy->Fill(mevent->gen_bquarks[i].E(), w);
    for (size_t j = i+1; j < nbquarks; ++j)
      h_bquark_pairdphi->Fill(reco::deltaPhi(mevent->gen_bquarks[i].Phi(), mevent->gen_bquarks[j].Phi()), w);
  }

  for (int igenv = 0; igenv < 2; ++igenv) {
    double genx = mevent->gen_lsp_decay[igenv*3+0];
    double geny = mevent->gen_lsp_decay[igenv*3+1];
    double genz = mevent->gen_lsp_decay[igenv*3+2];
    double genbs2ddist = mevent->mag(genx - mevent->bsx_at_z(genz),
                                     geny - mevent->bsy_at_z(genz) 
        );
    h_gen_bs2ddist->Fill(genbs2ddist, w);
  }
  
  h_minlspdist2d->Fill(mevent->minlspdist2d(), w);
  h_lspdist2d->Fill(mevent->lspdist2d(), w);
  h_lspdist3d->Fill(mevent->lspdist3d(), w);
  //h_llp_dphi->Fill(mevent->gen_lsp_phi[0]-mevent->gen_lsp_phi[1], w);

  //h_llp_pt_vecsum->Fill((mevent->gen_lsp_p4(0)+mevent->gen_lsp_p4(1)).Pt(), w);
  //h_llp0pt_llp1pt->Fill(std::max(mevent->gen_lsp_pt[0], mevent->gen_lsp_pt[1]), std::min(mevent->gen_lsp_pt[0], mevent->gen_lsp_pt[1]), w);
  double decay_quarks0_pt[2] = {-1,-1};
  double decay_quarks1_pt[2] = {-1,-1};
  double decaylsp0_pt = -1;
  double decaylsp1_pt = -1;
  double decay_jets0_pt[2] = {-1,-1};
  double decay_jets1_pt[2] = {-1,-1};
  double nmatched_0 = 0;
  double nmatched_1 = 0;

  double nelematched_0 = 0;
  double nelematched_1 = 0;
  double nmumatched_0 = 0;
  double nmumatched_1 = 0;
  double genele_0 = 0;
  double genele_1 = 0;
  double genmu_0 = 0;
  double genmu_1 = 0;

  for (size_t i=0; i<mevent->gen_daughters.size(); ++i){
    if (abs(mevent->gen_daughter_id[i])==1000006){
      // NOTE: this part only works for DispSUSY because of the pdgID and the number of daughters from each LLP
      // get pT for neutralinos from the decay of gluino --ignoring for now
      // this only works for splitSUSY samples because it's looking for stop(1000006) as gen_daughter
      // see vertex histos for the lepton distributions
      if (decaylsp0_pt>0){
        decaylsp1_pt = mevent->gen_daughters[i].Pt();
      }
      else{
        decaylsp0_pt = mevent->gen_daughters[i].Pt();
      }
    }
    else{
      // match jets to gen quarks from LLP decay
      double gd_eta = mevent->gen_daughters[i].Eta();
      double gd_phi = mevent->gen_daughters[i].Phi();
      int n_matched = 0;
      double pt_sum = 0;
      for (int ij = 0; ij<MAX_NJETS; ++ij){
        double dR2 = (mevent->nth_jet_eta(ij)-gd_eta)*(mevent->nth_jet_eta(ij)-gd_eta)+(mevent->nth_jet_phi(ij)-gd_phi)*(mevent->nth_jet_phi(ij)-gd_phi);
        if (dR2<0.16){
          n_matched += 1;
          pt_sum += mevent->nth_jet_pt(ij);
        }
      }

      if (abs(mevent->gen_daughter_id[i]) == 11) {
        std::vector<int> matched_ele_indx;
        std::vector<double> mindR;
        if (i < 2 ) genele_0 +=1;
        else if (i > 2) genele_1 +=1;

        for (int ie=0; ie<mevent->nelectrons(); ++ie){
          double dR = reco::deltaR(mevent->nth_ele_eta(ie), mevent->nth_ele_phi(ie), gd_eta, gd_phi);
          mindR.push_back(dR);
          matched_ele_indx.push_back(ie);
        }
        if (mindR.size() !=0) {
          h_gen_ele_closestdR->Fill(*min_element(mindR.begin(), mindR.end()), w);
          float best_dR = *min_element(mindR.begin(), mindR.end());
          int best_idx = std::min_element(mindR.begin(), mindR.end()) - mindR.begin();
          //since the electrons are ordered; the best mindR index can be used for all electron variables
          int bestele_idx = matched_ele_indx[best_idx];

          if (best_dR < 0.2) {
            float ele_dBV = mag(mevent->electron_x[bestele_idx] - mevent->bsx_at_z(mevent->electron_z[bestele_idx]), mevent->electron_y[bestele_idx] - mevent->bsy_at_z(mevent->electron_z[bestele_idx]));
            h_genmatch_recoele_dBV->Fill(ele_dBV, w);
            if (mevent->electron_pt[bestele_idx] >= 20) {
              if (mevent->electron_ID[bestele_idx][3] == 1) {
                if (i < 2) {
                  nelematched_0 +=1;
                }
                else if (i > 2) {
                  nelematched_1 +=1;
                }
              }
            }
          }
        }
      }
      else if (abs(mevent->gen_daughter_id[i]) == 13 ) {
        std::vector<double> mindR;
        std::vector<double> matched_mu_idx;
        if (i < 2 ) genmu_0 +=1;
        else if (i > 2) genmu_1 +=1;

        for (int im=0; im<mevent->nmuons(); ++im){
          double dR = reco::deltaR(mevent->nth_mu_eta(im), mevent->nth_mu_phi(im), gd_eta, gd_phi);
          mindR.push_back(dR);
          matched_mu_idx.push_back(im);
        }
        if (mindR.size() !=0) {
          h_gen_mu_closestdR->Fill(*min_element(mindR.begin(), mindR.end()), w);
          float best_dR = *min_element(mindR.begin(), mindR.end());
          int best_idx = std::min_element(mindR.begin(), mindR.end()) - mindR.begin();
          int bestmu_idx = matched_mu_idx[best_idx];

          if (best_dR < 0.2) {
            float mu_dBV = mag(mevent->muon_x[bestmu_idx] - mevent->bsx_at_z(mevent->muon_z[bestmu_idx]), mevent->muon_y[bestmu_idx] - mevent->bsy_at_z(mevent->muon_z[bestmu_idx]));
            h_genmatch_recomu_dBV->Fill(mu_dBV, w);
            if (mevent->muon_pt[bestmu_idx] >= 20) {
              if (mevent->muon_ID[bestmu_idx][1] == 1) {
                if (mevent->muon_iso[bestmu_idx] < 0.15) {
                  if (i < 2) {
                    nmumatched_0 +=1;
                  }
                  else if (i > 2) {
                    nmumatched_1 +=1;
                  }
                }
              }
            }

          }
        }
      }


      if (i<2){
        // daughter from the first LLP
        nmatched_0 += n_matched;
        if (decay_quarks0_pt[0]>=0){
          decay_quarks0_pt[1] = mevent->gen_daughters[i].Pt();
          decay_jets0_pt[1] = pt_sum;
        }
        else{
          decay_quarks0_pt[0] = mevent->gen_daughters[i].Pt();
          decay_jets0_pt[0] = pt_sum;
        }
      }
      else{
        // daughters from the second LLP
        nmatched_1 += n_matched;
        if (decay_quarks1_pt[0]>=0){
          decay_quarks1_pt[1] = mevent->gen_daughters[i].Pt();
          decay_jets1_pt[1] = pt_sum;
        }
        else{
          decay_quarks1_pt[0] = mevent->gen_daughters[i].Pt();
          decay_jets1_pt[0] = pt_sum;
        }
      }
    }
  }
  h_decay_lsp0pt_lsp1pt->Fill(std::max(decaylsp0_pt, decaylsp1_pt), std::min(decaylsp0_pt, decaylsp1_pt), w);
  h_decay_llp0_llp1_quark_sumpt->Fill(std::max(decay_quarks0_pt[0]+decay_quarks0_pt[1], decay_quarks1_pt[0]+decay_quarks1_pt[1]), std::min(decay_quarks0_pt[0]+decay_quarks0_pt[1], decay_quarks1_pt[0]+decay_quarks1_pt[1]), w);
  h_nmatchjet_llp->Fill(nmatched_0, w);
  h_nmatchjet_llp->Fill(nmatched_1, w);
  h_sum_matched_jetpt_llp->Fill(std::max(decay_jets0_pt[0]+decay_jets0_pt[1], decay_jets1_pt[0]+decay_jets1_pt[1]), std::min(decay_jets0_pt[0]+decay_jets0_pt[1], decay_jets1_pt[0]+decay_jets1_pt[1]), w);


  for (int igenv = 0; igenv < 2; ++igenv) {
    double genx = mevent->gen_lsp_decay[igenv*3+0];
    double geny = mevent->gen_lsp_decay[igenv*3+1];
    double genz = mevent->gen_lsp_decay[igenv*3+2];
    float genvtx_dBV = mag(genx- mevent->bsx_at_z(genz), geny - mevent->bsy_at_z(genz));
    double genbs2ddist = mevent->mag(genx - mevent->bsx_at_z(genz),
                                     geny - mevent->bsy_at_z(genz)
        );
    h_gen_bs2ddist->Fill(genbs2ddist, w);
    if (mevent->gen_daughters.size() != 0) {
      int genvtx_fl = abs(mevent->gen_daughter_id[igenv*2+1]);
      if (genvtx_fl == 11) {
        h_dau_genele_dBV->Fill(genvtx_dBV, w);
        if ( (genele_0 == 1 && nelematched_0 == 1) || (genele_1 == 1 && nelematched_1 == 1) ) {
          h_genmatchele_dBV->Fill(genvtx_dBV, w);
        }
      }
      else if (genvtx_fl == 13) {
        h_dau_genmu_dBV->Fill(genvtx_dBV, w);
        if ( (genmu_0 == 1 && nmumatched_0 == 1) || (genmu_1 == 1 && nmumatched_1 == 1) ) {
          h_genmatchmu_dBV->Fill(genvtx_dBV, w);
        }
      }
    }

  }

  //////////////////////////////////////////////////////////////////////////////

  */
  h_hlt_bits->Fill(0., w);
  h_l1_bits->Fill(0., w);
  for (int i = 0; i < mfv::n_hlt_paths; ++i) {
    if (mevent->found_hlt(i)) h_hlt_bits->Fill(1+2*i,   w);
    if (mevent->pass_hlt (i)) h_hlt_bits->Fill(1+2*i+1, w);
  }
  for (int i = 0; i < mfv::n_l1_paths; ++i) {
    if (mevent->found_l1(i)) h_l1_bits->Fill(1+2*i,   w);
    if (mevent->pass_l1 (i)) h_l1_bits->Fill(1+2*i+1, w);
  }
  /*

  //////////////////////////////////////////////////////////////////////////////

  h_npu->Fill(mevent->npu, w);

  h_bsx->Fill(mevent->bsx, w);
  h_bsy->Fill(mevent->bsy, w);
  h_bsz->Fill(mevent->bsz, w);
  h_bsphi->Fill(atan2(mevent->bsy, mevent->bsx), w);
  */

  fill_by_hlt(h_npv, mevent, mevent->npv, w);
  for (auto h : { h_pvx, h_pvxwide }) h->Fill(mevent->pvx - mevent->bsx_at_z(mevent->pvz), w);
  for (auto h : { h_pvy, h_pvywide }) h->Fill(mevent->pvy - mevent->bsy_at_z(mevent->pvz), w);
  h_pvz->Fill(mevent->pvz - mevent->bsz, w);
  h_pvcxx->Fill(mevent->pvcxx, w);
  h_pvcxy->Fill(mevent->pvcxy, w);
  h_pvcxz->Fill(mevent->pvcxz, w);
  h_pvcyy->Fill(mevent->pvcyy, w);
  h_pvcyz->Fill(mevent->pvcyz, w);
  h_pvczz->Fill(mevent->pvczz, w);
  h_pvphi->Fill(atan2(mevent->pvy - mevent->bsy_at_z(mevent->pvz), mevent->pvx - mevent->bsx_at_z(mevent->pvz)), w);
  h_pvntracks->Fill(mevent->pv_ntracks, w);
  h_pvscore->Fill(mevent->pv_score, w);
  h_pvrho->Fill(mevent->pv_rho(), w);
  for (auto h : { h_pvrho, h_pvrhowide }) h->Fill(mevent->pv_rho(), w);
  for (size_t i = 0; i < mevent->npv; ++i) {
    const float z = mevent->pv_z(i);
    const float x = mevent->pv_x(i) - mevent->bsx_at_z(z);
    const float y = mevent->pv_y(i) - mevent->bsy_at_z(z);
    for (auto h : { h_pvsx, h_pvsxwide }) h->Fill(x, w);
    for (auto h : { h_pvsy, h_pvsywide }) h->Fill(y, w);
    h_pvsz->Fill(z, w);
    for (auto h : { h_pvsrho, h_pvsrhowide }) h->Fill(hypot(x,y), w);
    h_pvsphi->Fill(atan2(y,x), w);
    h_pvsscore->Fill(mevent->pv_score_(i), w);

    jmt::MinValue mindz, mindz_minscore;
    jmt::MaxValue maxdz, maxdz_minscore;
    for (size_t j = i+1; j < mevent->npv; ++j) {
      const float z2 = mevent->pv_z(j);
      //const float x2 = mevent->pv_x(j) - mevent->bsx_at_z(z);
      //const float y2 = mevent->pv_y(j) - mevent->bsy_at_z(z);
      const float dz = fabs(z-z2);
      h_pvsdz->Fill(dz, w);
      mindz(dz), maxdz(dz);
      if (mevent->pv_score_(i) > 50e3 && mevent->pv_score_(j) > 50e3)
        mindz_minscore(dz), maxdz_minscore(dz);
    }
    h_pvsmindz->Fill(mindz, w);
    h_pvsmaxdz->Fill(maxdz, w);
    h_pvsmindz_minscore->Fill(mindz_minscore, w);
    h_pvsmaxdz_minscore->Fill(maxdz_minscore, w);
  }

  fill_by_pu(h_njets, mevent, mevent->njets(), w); // h_njets->Fill(mevent->njets(), w);
  fill_by_pu(h_njets20, mevent, mevent->njets(20), w); // h_njets20->Fill(mevent->njets(20), w);

  for (int i = 0; i < MAX_NJETS; ++i) {
    fill_by_hlt(h_jet_pt[i], mevent, mevent->nth_jet_pt(i), w);
    fill_by_hlt(h_jet_eta[i], mevent, mevent->nth_jet_eta(i), w);
    fill_by_hlt(h_jet_phi[i], mevent, mevent->nth_jet_phi(i), w);
  }
  fill_by_hlt(h_jet_ht, mevent, mevent->jet_ht(mfv::min_jet_pt), w); // h_jet_ht->Fill(mevent->jet_ht(mfv::min_jet_pt), w);
  fill_by_hlt(h_jet_ht_30, mevent, mevent->jet_ht(30), w);
  fill_by_hlt(h_jet_ht_40, mevent, mevent->jet_ht(40), w); // h_jet_ht_40->Fill(mevent->jet_ht(40), w);

  for (size_t ijet = 0; ijet < mevent->jet_id.size(); ++ijet) {
    if (mevent->jet_pt[ijet] < mfv::min_jet_pt)
      continue;
    fill_by_hlt(h_jet_pt[MAX_NJETS], mevent, mevent->jet_pt[ijet], w);
    fill_by_hlt(h_jet_eta[MAX_NJETS], mevent, mevent->jet_eta[ijet], w);
    fill_by_hlt(h_jet_phi[MAX_NJETS], mevent, mevent->jet_phi[ijet], w);
    fill_by_hlt(h_jet_energy, mevent, mevent->jet_energy[ijet], w);
    for (size_t jjet = ijet+1; jjet < mevent->jet_id.size(); ++jjet) {
      if (mevent->jet_pt[jjet] < mfv::min_jet_pt)
        continue;
      fill_by_hlt(h_jet_pairdphi, mevent, reco::deltaPhi(mevent->jet_phi[ijet], mevent->jet_phi[jjet]), w);
      fill_by_hlt(h_jet_pairdr, mevent, reco::deltaR(mevent->jet_eta[ijet], mevent->jet_phi[ijet], mevent->jet_eta[jjet], mevent->jet_phi[jjet]), w);
    }
  }
  /*

  std::vector<float> all_lep_sigmadxy;
  std::vector<float> all_lep_pt;

  std::vector<float> all_sellep_sigmadxy;
  std::vector<float> all_sellep_pt;

  h_nmuons->Fill(mevent->nmuons(), w);
  h_nelectrons->Fill(mevent->nelectrons(), w);
  h_nleptons->Fill(mevent->nlep(), w);
  std::vector<int> nmuons{ 0, 0, 0 };
  std::vector<int> nelectrons{ 0, 0, 0, 0 };

  std::vector<std::tuple<std::string, int, float, float>> lep_tuple; // store the lep (as long as pt >= 50) {lep, idx, pt, dxy}
  std::vector<std::tuple<std::string, int, float, float>> leading_lep{{"leptype", -1, -999.0, -999.0}, {"leptype", -1, -999.0, -999.0}};


  //placeholder 2d vector to be able to fill nsellepton histo for all the different cases; 1st is el, 2nd is mu
  std::vector<std::vector<int>> nlept_idx{
  					  { 0, 1 },
  					  { 1, 2 },
  					  { 2, 3 },
  					  { 1, 3 },
  					  { 0, 3 },
  					  { 0, 2 } };

  //muons
  int nselmu = 0;
  int nselmu_nsigma =0;
  int nmu_nsigma = 0;
  for (int imu = 0; imu < mevent->nmuons(); ++imu) {
    if (mevent->muon_pt[imu] >= 50.0) {
      lep_tuple.push_back(std::make_tuple("muon", imu, mevent->muon_pt[imu], fabs(mevent->muon_dxybs[imu])));
    }
    all_lep_sigmadxy.push_back((fabs(mevent->muon_dxybs[imu]) / mevent->muon_dxyerr[imu]));
    all_lep_pt.push_back(mevent->muon_pt[imu]);

    if (mevent->muon_ID[imu][1] == 1) {
      if (mevent->muon_pt[imu] >= 50) {
        if (mevent->muon_iso[imu] < 0.15) {
          nselmu += 1;
          h_selmu_pt->Fill(mevent->muon_pt[imu], w);
          h_selmu_dxybs->Fill(fabs(mevent->muon_dxybs[imu]), w);
          h_selmu_dxyerr->Fill(mevent->muon_dxyerr[imu], w);
          h_selmu_nsigmadxy->Fill(fabs(mevent->muon_dxybs[imu]) / mevent->muon_dxyerr[imu], w);
          h_selmu_absdz->Fill(fabs(mevent->muon_dz[imu]));
          if ((fabs(mevent->muon_dxybs[imu]) / mevent->muon_dxyerr[imu]) > 3) {
            nselmu_nsigma +=1;
          }
          all_sellep_sigmadxy.push_back((fabs(mevent->muon_dxybs[imu]) / mevent->muon_dxyerr[imu]));
          all_sellep_pt.push_back(mevent->muon_pt[imu]);
        }
      }
    }
    for (int j = 0; j < 3; ++j) {

      if (mevent->muon_ID[imu][j] == 1) {
  	    nmuons[j] += 1;
   	
        h_muon_pt_[j]->Fill(mevent->muon_pt[imu], w);
        h_muon_eta_[j]->Fill(mevent->muon_eta[imu], w);
        h_muon_phi_[j]->Fill(mevent->muon_phi[imu], w);
        h_muon_iso_[j]->Fill(mevent->muon_iso[imu], w);
        h_muon_dxybs_[j]->Fill(mevent->muon_dxybs[imu], w);
        h_muon_nsigmadxy_[j]->Fill(mevent->muon_dxybs[imu] / mevent->muon_dxyerr[imu], w);
        h_muon_dz_[j]->Fill(mevent->muon_dz[imu], w);
        h_muon_npxhits_[j]->Fill(mevent->muon_npxhits(imu), w);
        h_muon_nsthits_[j]->Fill(mevent->muon_nsthits(imu), w);
        h_muon_nhits_[j]->Fill(mevent->muon_nhits(imu) , w);
        h_muon_nstlayers_[j]->Fill(mevent->muon_nstlayers(imu), w);
        h_muon_npxlayers_[j]->Fill(mevent->muon_npxlayers(imu), w);
        h_muon_nlayers_[j]->Fill(mevent->muon_nlayers(imu), w);
        if ((fabs(mevent->muon_dxybs[imu]) / mevent->muon_dxyerr[imu]) > 3) {
          nmu_nsigma +=1;
        }
      }
    }
  }

  for (int j = 0; j < 3; ++j) {
    h_nmuons_[j]->Fill(nmuons[j], w);
  }
  h_nselmu->Fill(nselmu, w);
  h_nselmu_nsigma->Fill(nselmu_nsigma, w);
  h_nmu_nsigma->Fill(nmu_nsigma, w);

  //electrons
  int nselele = 0;
  int nselele_nsigma = 0;
  int nele_nsigma = 0;
  for (int iel = 0; iel < mevent->nelectrons(); ++iel) {
    if (mevent->electron_pt[iel] >= 50.0) {
      lep_tuple.push_back(std::make_tuple("electron", iel, mevent->electron_pt[iel], fabs(mevent->electron_dxybs[iel])));
    }
    all_lep_sigmadxy.push_back((fabs(mevent->electron_dxybs[iel]) / mevent->electron_dxyerr[iel]));
    all_lep_pt.push_back(mevent->electron_pt[iel]);

    if (mevent->electron_ID[iel][3] == 1) {
      if (mevent->electron_pt[iel] >= 50) {
        nselele += 1;
        h_selele_pt->Fill(mevent->electron_pt[iel], w);
        h_selele_dxybs->Fill(fabs(mevent->electron_dxybs[iel]), w);
        h_selele_dxyerr->Fill(mevent->electron_dxyerr[iel], w);
        h_selele_nsigmadxy->Fill(fabs(mevent->electron_dxybs[iel]) / mevent->electron_dxyerr[iel], w);
        h_selele_absdz->Fill(fabs(mevent->electron_dz[iel]));
        if ((fabs(mevent->electron_dxybs[iel]) / mevent->electron_dxyerr[iel]) > 3) {
          nselele_nsigma +=1;
        }
        all_sellep_sigmadxy.push_back((fabs(mevent->electron_dxybs[iel]) / mevent->electron_dxyerr[iel]));
        all_sellep_pt.push_back(mevent->electron_pt[iel]);
      }
    }

    for (int j = 0; j < 4; ++j) {

      if (mevent->electron_ID[iel][j] == 1) {
      	nelectrons[j] +=1;
      
        h_electron_pt_[j]->Fill(mevent->electron_pt[iel], w);
        h_electron_eta_[j]->Fill(mevent->electron_eta[iel], w);
        h_electron_phi_[j]->Fill(mevent->electron_phi[iel], w);
        h_electron_iso_[j]->Fill(mevent->electron_iso[iel], w);	
        h_electron_dxybs_[j]->Fill(mevent->electron_dxybs[iel], w);
        h_electron_nsigmadxy_[j]->Fill(mevent->electron_dxybs[iel] / mevent->electron_dxyerr[iel], w);
        h_electron_dz_[j]->Fill(mevent->electron_dz[iel], w);
        h_electron_npxhits_[j]->Fill(mevent->electron_npxhits(iel), w);
        h_electron_nsthits_[j]->Fill(mevent->electron_nsthits(iel), w);
        h_electron_nhits_[j]->Fill(mevent->electron_nhits(iel), w);
        h_electron_nstlayers_[j]->Fill(mevent->electron_nstlayers(iel), w);
        h_electron_npxlayers_[j]->Fill(mevent->electron_npxlayers(iel), w);
        h_electron_nlayers_[j]->Fill(mevent->electron_nlayers(iel), w);
        if ((fabs(mevent->electron_dxybs[iel]) / mevent->electron_dxyerr[iel]) > 3) {
          nele_nsigma +=1;
        }
      }
    
      if (mevent->electron_isEB[iel] == 1) {
    	  h_electron_dz_EB_[j]->Fill(mevent->electron_dz[iel], w);
      }

      else if (mevent->electron_isEE[iel] == 1) {
    	  h_electron_dz_EE_[j]->Fill(mevent->electron_dz[iel], w);
      }
    }
  }

  for (int j = 0; j < 4; ++j) {
    h_nelectrons_[j]->Fill(nelectrons[j], w);
  }
  h_nselele->Fill(nselele, w);
  h_nselele_nsigma->Fill(nselele_nsigma, w);
  h_nele_nsigma->Fill(nele_nsigma, w);

  h_nselleptons_nsigma->Fill(nselele_nsigma + nselmu_nsigma, w);
  h_nleptons_nsigma->Fill(nele_nsigma + nmu_nsigma, w);

  // to get the correct muon, electron -- have to reference the lepton index
  for (int l = 0; l < 6; ++l) {
      h_nleptons_pass_[l]->Fill((nmuons[nlept_idx[l][0]] + nelectrons[nlept_idx[l][1]]), w);
  }

  //now time to get the two highest lep pairs
  //first need to sort the tuple
  std::sort(lep_tuple.begin(), lep_tuple.end(), [](auto &left, auto &right) {
      return std::get<2>(left) > std::get<2>(right);
  });

  //now fill the two highest lep, sellep pairs --> but we can only do it as long as lep_tuple has >= 1
  int ilep = 0;
  for (const auto& n : lep_tuple) {
    std::get<0>(leading_lep[ilep]) = std::get<0>(n); //type
    std::get<1>(leading_lep[ilep]) = std::get<1>(n); // idx
    std::get<2>(leading_lep[ilep]) = std::get<2>(n); //pt
    std::get<3>(leading_lep[ilep]) = std::get<3>(n); //dxy
    ilep +=1;
    if (ilep >= 2) break;
  }

  if (std::get<2>(leading_lep[0]) != -999.0) h_leadinglep_dxy_vs_pt->Fill(std::get<2>(leading_lep[0]), std::get<3>(leading_lep[0]), w);
  if (std::get<2>(leading_lep[1]) != -999.0) h_subleadinglep_dxy_vs_pt->Fill(std::get<2>(leading_lep[1]), std::get<3>(leading_lep[1]), w);

  if (all_lep_sigmadxy.empty())
    h_lepton_nsigma_v_pt->Fill(-999.0, -999.0, w);
  if (!all_lep_sigmadxy.empty()) {
    for(unsigned int i = 0; i < all_lep_sigmadxy.size(); i++){
      h_lepton_nsigma_v_pt->Fill(all_lep_pt[i], all_lep_sigmadxy[i]);
    }
  }
  if (all_sellep_sigmadxy.empty())
    h_sellepton_nsigma_v_pt->Fill(-999.0, -999.0,w);
  if (!all_sellep_sigmadxy.empty()) {
    for(unsigned int i = 0; i < all_sellep_sigmadxy.size(); i++){
      h_sellepton_nsigma_v_pt->Fill(all_sellep_pt[i], all_sellep_sigmadxy[i]);
    }
  }
  */
  
  // // now to check the relation between jets and electrons/muons
  // // only considering selected leptons (pt, eta, iso) 
  int highjet = 0;
  for (size_t ijet = 0; ijet < mevent->jet_id.size(); ++ijet) {
    if (mevent->jet_pt[ijet] < mfv::min_jet_pt)
      continue;
    highjet +=1;
    int highel = 0;
    for (int iselel = 0; iselel < mevent->nelectrons(); ++iselel) {
      if (mevent->electron_ID[iselel][3] == 1) {
        if (mevent->electron_pt[iselel] > 35) {
          if (abs(mevent->electron_eta[iselel]) < 2.5) {
            if (mevent->electron_iso[iselel] < 0.1) {
              highel +=1;
              if (highjet < 3 && highel < 2) {
                h_jetel_pairdphi->Fill(reco::deltaPhi(mevent->jet_phi[ijet], mevent->electron_phi[iselel]), w);
                h_jetel_pairdr->Fill(reco::deltaR(mevent->jet_eta[ijet], mevent->jet_phi[ijet], mevent->electron_eta[iselel], mevent->electron_phi[iselel]), w);
              }
            }
          }
        }
      }
    }
    int highmu = 0;
    for (int iselmu = 0; iselmu < mevent->nmuons(); ++iselmu) {
      if (mevent->muon_ID[iselmu][1] == 1) {
        if (mevent->muon_pt[iselmu] > 26) {
          if (abs(mevent->muon_eta[iselmu]) < 2.4) {
            if (mevent->muon_iso[iselmu] < 0.15) {
              highmu +=1;
            if (highjet < 3 && highmu < 2) {
              h_jetmu_pairdphi->Fill(reco::deltaPhi(mevent->jet_phi[ijet], mevent->muon_phi[iselmu]), w);
              h_jetmu_pairdr->Fill(reco::deltaR(mevent->jet_eta[ijet], mevent->jet_phi[ijet], mevent->muon_eta[iselmu], mevent->muon_phi[iselmu]), w);
              }
            }
          }
        }
      }
    }
  }
  /*
  
  h_met->Fill(mevent->met(), w);
  h_metphi->Fill(mevent->metphi(), w);
  h_metnomu->Fill(mevent->metNoMu(), w);
  h_metnomuphi->Fill(mevent->metNoMuphi(), w);
  */

  for (int i = 0; i < 3; ++i) {
    fill_by_hlt(h_nbtags[i], mevent, mevent->nbtags(i), w);
    h_nbtags_v_bquark_code[i]->Fill(mevent->gen_flavor_code, mevent->nbtags(i), w);
  }
  const int ibtag = 2; // tight only
  for (size_t ijet = 0; ijet < mevent->jet_id.size(); ++ijet) {
    if (mevent->jet_pt[ijet] < mfv::min_jet_pt)
      continue;
    fill_by_hlt(h_jet_bdisc_csv, mevent, mevent->jet_bdisc_csv[ijet], w);
    fill_by_hlt(h_jet_bdisc_deepcsv, mevent, mevent->jet_bdisc_deepcsv[ijet], w);
    fill_by_hlt(h_jet_bdisc_deepflav[MAX_NJETS_FOR_BDISC], mevent, mevent->jet_bdisc_deepflav[ijet], w);
    if (ijet < MAX_NJETS_FOR_BDISC) {
      fill_by_hlt(h_jet_bdisc_deepflav[ijet], mevent, mevent->jet_bdisc_deepflav[ijet], w);
    };
    h_jet_bdisc_deepflav_v_bquark_code->Fill(mevent->gen_flavor_code, mevent->jet_bdisc_deepflav[ijet], w);
    if (mevent->is_btagged(ijet, ibtag)) {
      fill_by_hlt(h_bjet_pt, mevent, mevent->jet_pt[ijet], w);
      fill_by_hlt(h_bjet_eta, mevent, mevent->jet_eta[ijet], w);
      fill_by_hlt(h_bjet_phi, mevent, mevent->jet_phi[ijet], w);
      fill_by_hlt(h_bjet_energy, mevent, mevent->jet_energy[ijet], w);
      for (size_t jjet = ijet+1; jjet < mevent->jet_id.size(); ++jjet) {
        if (mevent->jet_pt[jjet] < mfv::min_jet_pt)
          continue;
        if (mevent->is_btagged(jjet, ibtag)) {
          fill_by_hlt(h_bjet_pairdphi, mevent, reco::deltaPhi(mevent->jet_phi[ijet], mevent->jet_phi[jjet]), w);
        }
      }
    }
  }

  //////////////////////////////////////////////////////////////////////////////

  const size_t n_vertex_seed_tracks = mevent->n_vertex_seed_tracks();
  std::vector<int> track_which_jet;
  
  int n_vertex_seed_tracks_eta[eta_num_regions] = {}; // Counting #vertex seed tracks falling into each region
  // n_vertex_seed_tracks_eta[int(eta_all)] = n_vertex_seed_tracks;
  for (size_t i = 0; i < n_vertex_seed_tracks; ++i) {
    if (filter_seed_tracks_w_low_pt && get_general_pt_region(mevent->vertex_seed_track_pt(i)) == pt_none) {
      continue;
    }
    n_vertex_seed_tracks_eta[int(eta_all)] += 1;
    const int region = int(get_general_eta_region(mevent->vertex_seed_track_eta[i]));
    if (region >= 0) {
      n_vertex_seed_tracks_eta[region] += 1;
    }
  }
  //for (int i = 0; i < eta_num_regions; ++i) {
  //  h_n_vertex_seed_tracks[i]->Fill(n_vertex_seed_tracks_eta[i], w);
  //}
  fill_by_pu(h_n_vertex_seed_tracks, mevent, n_vertex_seed_tracks_eta[int(eta_all)], w);
  // h_n_vertex_seed_tracks->Fill(n_vertex_seed_tracks, w);
  for (size_t i = 0; i < n_vertex_seed_tracks; ++i) {
    if (filter_seed_tracks_w_low_pt && get_general_pt_region(mevent->vertex_seed_track_pt(i)) == pt_none) {
      continue;
    }
    /*
    const double corr_2d_entries[corr_2d_num_axes] = { // Fill the 2D plots
      mevent->vertex_seed_track_dxy[i],
      mevent->vertex_seed_track_err_dxy[i],
      mevent->vertex_seed_track_pt(i),
      mevent->vertex_seed_track_err_pt[i] / mevent->vertex_seed_track_pt(i),
      mevent->vertex_seed_track_eta[i],
      mevent->vertex_seed_track_phi[i],
      double(mevent->vertex_seed_track_nlayers(i)),
      double(mevent->vertex_seed_track_npxlayers(i)),
      double(mevent->vertex_seed_track_nstlayers(i)),
      mevent->vertex_seed_track_dz[i],
      mevent->vertex_seed_track_err_dz[i],
    };
    for (int j = 0; j < corr_2d_num_axes; ++j) {
      for (int k = 0; k < corr_2d_num_axes; ++k) {
        if (j==k) {continue;};
        h_vertex_seed_track_corr_2d[j][k]->Fill(corr_2d_entries[j], corr_2d_entries[k], w);
      }
    }
    */
    fill_by_pu(h_vertex_seed_track_chi2dof, mevent, mevent->vertex_seed_track_chi2dof[i], w);
    fill_by_pu(h_vertex_seed_track_q, mevent, mevent->vertex_seed_track_q(i), w);
    fill_by_pu(h_vertex_seed_track_pt, mevent, mevent->vertex_seed_track_pt(i), w);
    // h_vertex_seed_track_pt->Fill(mevent->vertex_seed_track_pt(i), w);
    // if (abs(mevent->vertex_seed_track_eta[i])<1.4){
      // h_vertex_seed_track_pt_barrel->Fill(mevent->vertex_seed_track_pt(i), w);
    // }
    // else{
      // h_vertex_seed_track_pt_endcap->Fill(mevent->vertex_seed_track_pt(i), w);
    // }
    TVector3 v;
    v.SetPtEtaPhi(mevent->vertex_seed_track_pt(i),mevent->vertex_seed_track_eta[i],mevent->vertex_seed_track_phi[i]);
    fill_by_pu(h_vertex_seed_track_p, mevent, v.Mag(), w);

    h_vertex_seed_track_eta->Fill(mevent->vertex_seed_track_eta[i], w);
    fill_by_pu(h_vertex_seed_track_phi, mevent, mevent->vertex_seed_track_phi[i], w);
    h_vertex_seed_track_phi_v_eta->Fill(mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_phi[i], w);
    fill_by_pu(h_vertex_seed_track_dxy, mevent, mevent->vertex_seed_track_dxy[i], w);
    fill_by_pu(h_vertex_seed_track_dz, mevent, mevent->vertex_seed_track_dz[i], w);
    fill_by_pu(h_vertex_seed_track_err_pt, mevent, mevent->vertex_seed_track_err_pt[i] / mevent->vertex_seed_track_pt(i), w);
    fill_by_pu(h_vertex_seed_track_err_eta, mevent, mevent->vertex_seed_track_err_eta[i], w);
    fill_by_pu(h_vertex_seed_track_err_phi, mevent, mevent->vertex_seed_track_err_phi[i], w);
    fill_by_pu(h_vertex_seed_track_err_dxy, mevent, mevent->vertex_seed_track_err_dxy[i], w);
    fill_by_pu(h_vertex_seed_track_rescale_err_dxy, mevent, mevent->vertex_seed_track_rescale_err_dxy[i], w);
    fill_by_pu(h_vertex_seed_track_err_dz, mevent, mevent->vertex_seed_track_err_dz[i], w);
    fill_by_pu(h_vertex_seed_track_nsigmadxy, mevent, mevent->vertex_seed_track_dxy[i]/mevent->vertex_seed_track_err_dxy[i], w);
    fill_by_pu(h_vertex_seed_track_rescale_nsigmadxy, mevent, mevent->vertex_seed_track_dxy[i]/mevent->vertex_seed_track_rescale_err_dxy[i], w);
    fill_general_eta(h_vertex_seed_track_npxhits, mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_npxhits(i), w);
    fill_general_eta(h_vertex_seed_track_nsthits, mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_nsthits(i), w);
    fill_general_eta(h_vertex_seed_track_nhits, mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_nhits(i), w);
    fill_general_eta(h_vertex_seed_track_npxlayers, mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_npxlayers(i), w);
    fill_general_eta(h_vertex_seed_track_nstlayers, mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_nstlayers(i), w);
    fill_general_eta(h_vertex_seed_track_nlayers, mevent->vertex_seed_track_eta[i], mevent->vertex_seed_track_nlayers(i), w);

    double match_threshold = 1.3;
    int jet_index = 255;
    for (unsigned j = 0; j < mevent->jet_track_which_jet.size(); ++j) {
      double a = fabs(mevent->vertex_seed_track_pt(i) - fabs(mevent->jet_track_qpt[j])) + 1;
      double b = fabs(mevent->vertex_seed_track_eta[i] - mevent->jet_track_eta[j]) + 1;
      double c = fabs(mevent->vertex_seed_track_phi[i] - mevent->jet_track_phi[j]) + 1;
      if (a * b * c < match_threshold) {
        match_threshold = a * b * c;
        jet_index = mevent->jet_track_which_jet[j];
      }
    }
    if (jet_index != 255) {
      track_which_jet.push_back((int) jet_index);
    }
  }
  int njet_seedtrack = 0;
  for (size_t i = 0; i<mevent->jet_id.size(); ++i){
    int n_seedtrack = std::count(track_which_jet.begin(), track_which_jet.end(), i);
    njet_seedtrack += n_seedtrack;
    if (i<MAX_NJETS)
      fill_by_hlt(h_jet_nseedtrack[i], mevent, n_seedtrack, w);
  }
  fill_by_hlt(h_jet_nseedtrack[MAX_NJETS], mevent, njet_seedtrack, w);
}

DEFINE_FWK_MODULE(MFVEventHistos);
