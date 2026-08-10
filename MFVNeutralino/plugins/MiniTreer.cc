#include "TTree.h"
#include "CommonTools/UtilAlgos/interface/TFileService.h"
#include "FWCore/Framework/interface/EDAnalyzer.h"
#include "FWCore/Framework/interface/ESHandle.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ServiceRegistry/interface/Service.h"
#include "JMTucker/MFVNeutralinoFormats/interface/Event.h"
#include "JMTucker/MFVNeutralinoFormats/interface/VertexAux.h"
#include "JMTucker/MFVNeutralino/interface/MiniNtuple.h"
#include "JMTucker/MFVNeutralino/interface/CaloJetVariations.h"
#include "JMTucker/Tools/interface/Utilities.h"

class MFVMiniTreer : public edm::EDAnalyzer {
public:
  explicit MFVMiniTreer(const edm::ParameterSet&);
  void analyze(const edm::Event&, const edm::EventSetup&);

  MFVVertexAux xform_vertex(const MFVEvent&, const MFVVertexAux&) const;

  const edm::EDGetTokenT<MFVEvent> event_token;
  const edm::EDGetTokenT<MFVVertexAuxCollection> vertex_token;
  const edm::EDGetTokenT<double> weight_token;
  const edm::EDGetTokenT<double> ggH_pTH_weight_token;

  const bool save_tracks;
  const bool no_tree;
  // Calo-jet JES/JER variation (interface/CaloJetVariations.h): a variation tree stores the varied calo-jet
  // pT (and energy), matching what its AnalysisCuts used. The nominal tree stores the jets as they are.
  const mfv::CaloJetVariator calo_jet_variator;

  TH1F* h_nsv;
  TH1F* h_nsvsel;

  mfv::MiniNtuple nt;
  TTree* tree;
};

MFVMiniTreer::MFVMiniTreer(const edm::ParameterSet& cfg)
  : event_token(consumes<MFVEvent>(cfg.getParameter<edm::InputTag>("event_src"))),
    vertex_token(consumes<MFVVertexAuxCollection>(cfg.getParameter<edm::InputTag>("vertex_src"))),
    weight_token(consumes<double>(cfg.getParameter<edm::InputTag>("weight_src"))),
    ggH_pTH_weight_token(consumes<double>(cfg.getParameter<edm::InputTag>("ggH_pTH_weight_src"))),
    save_tracks(cfg.getParameter<bool>("save_tracks")),
    no_tree(cfg.getParameter<bool>("no_tree")),
    calo_jet_variator(cfg.getParameter<std::string>("calo_jet_variation"),
                      cfg.getParameter<double>("calo_jet_jes_shift"),
                      cfg.getParameter<double>("calo_jet_jer_rho"))
{
  edm::Service<TFileService> fs;

  h_nsv = fs->make<TH1F>("h_nsv", "", 10, 0, 10);
  h_nsvsel = fs->make<TH1F>("h_nsvsel", "", 10, 0, 10);

  tree = fs->make<TTree>("t", "");
  mfv::write_to_tree(tree, nt);
}

MFVVertexAux MFVMiniTreer::xform_vertex(const MFVEvent& mevent, const MFVVertexAux& v) const {
  MFVVertexAux v2(v);
  v2.x -= mevent.bsx_at_z(v.z);
  v2.y -= mevent.bsy_at_z(v.z);
  v2.z -= mevent.bsz;
  return v2;
}

void MFVMiniTreer::analyze(const edm::Event& event, const edm::EventSetup&) {
  const bool is_mc = !event.isRealData();

  nt.clear();
  nt.run   = event.id().run();
  nt.lumi  = event.luminosityBlock();
  nt.event = event.id().event();

  edm::Handle<MFVEvent> mevent;
  event.getByToken(event_token, mevent);

  nt.gen_flavor_code = mevent->gen_flavor_code;
  
  // nt.pass_hlt is currently an unsigned int, i.e. 32 bits available
  static_assert(mfv::n_hlt_paths <= 32); 
  nt.pass_hlt = mevent->pass_hlt_bits();
  nt.l1_htt = mevent->l1_htt;
  nt.l1_myhtt = mevent->l1_myhtt;
  nt.l1_myhttwbug = mevent->l1_myhttwbug;
  nt.hlt_ht = mevent->hlt_ht;
  nt.met = mevent->met();

  nt.bsx = mevent->bsx;
  nt.bsy = mevent->bsy;
  nt.bsz = mevent->bsz;
  nt.bsdxdz = mevent->bsdxdz;
  nt.bsdydz = mevent->bsdydz;

  nt.npv = int2uchar(mevent->npv);
  nt.pvx = mevent->pvx - mevent->bsx_at_z(mevent->pvz);
  nt.pvy = mevent->pvy - mevent->bsy_at_z(mevent->pvz);
  nt.pvz = mevent->pvz - mevent->bsz;
  nt.npu = is_mc ? int2uchar(mevent->npu) : 0;

  edm::Handle<double> weight;
  event.getByToken(weight_token, weight);
  nt.weight = *weight;

  edm::Handle<double> ggH_pTH_weight;
  event.getByToken(ggH_pTH_weight_token, ggH_pTH_weight);
  nt.ggH_pTH_weight = *ggH_pTH_weight;

  nt.ren_weight_up = mevent->ren_weight_up;
  nt.ren_weight_dn = mevent->ren_weight_dn;
  nt.fac_weight_up = mevent->fac_weight_up;
  nt.fac_weight_dn = mevent->fac_weight_dn;

  nt.misc_weights.assign(mevent->misc.begin(), mevent->misc.end());

  nt.njets = int2uchar(mevent->njets(mfv::min_jet_pt));
  if (nt.njets > 50)
    throw cms::Exception("CheckYourPremises") << "too many jets in event: " << int(nt.njets);

  for (int i = 0; i < mevent->njets(); ++i) {
    if (mevent->jet_pt[i] < mfv::min_jet_pt)
      continue;
    nt.jet_pt[i] = mevent->jet_pt[i];
    nt.jet_eta[i] = mevent->jet_eta[i];
    nt.jet_phi[i] = mevent->jet_phi[i];
    nt.jet_energy[i] = mevent->jet_energy[i];
    nt.jet_id[i] = mevent->jet_id[i];
    nt.jet_bdisc_csv[i] = mevent->jet_bdisc_csv[i];
    nt.jet_bdisc_deepcsv[i] = mevent->jet_bdisc_deepcsv[i];
    nt.jet_bdisc_deepflav[i] = mevent->jet_bdisc_deepflav[i];

    if (mevent->pf_offline_jet_hlt_pt.size() > size_t(i)) {
      nt.pf_offline_jet_hlt_pt[i] = mevent->pf_offline_jet_hlt_pt[i];
      nt.pf_offline_jet_hlt_eta[i] = mevent->pf_offline_jet_hlt_eta[i];
      nt.pf_offline_jet_hlt_phi[i] = mevent->pf_offline_jet_hlt_phi[i];
      nt.pf_offline_jet_hlt_energy[i] = mevent->pf_offline_jet_hlt_energy[i];
      nt.pf_offline_displaced_jet_hlt_pt[i] = mevent->pf_offline_displaced_jet_hlt_pt[i];
      nt.pf_offline_displaced_jet_hlt_eta[i] = mevent->pf_offline_displaced_jet_hlt_eta[i];
      nt.pf_offline_displaced_jet_hlt_phi[i] = mevent->pf_offline_displaced_jet_hlt_phi[i];
      nt.pf_offline_displaced_jet_hlt_energy[i] = mevent->pf_offline_displaced_jet_hlt_energy[i];
    }
    else {
      assert(mevent->pf_offline_jet_hlt_pt.size() == 0);
      nt.pf_offline_jet_hlt_pt[i] = -1;
      nt.pf_offline_jet_hlt_eta[i] = -1;
      nt.pf_offline_jet_hlt_phi[i] = -1;
      nt.pf_offline_jet_hlt_energy[i] = -1;
      nt.pf_offline_displaced_jet_hlt_pt[i] = -1;
      nt.pf_offline_displaced_jet_hlt_eta[i] = -1;
      nt.pf_offline_displaced_jet_hlt_phi[i] = -1;
      nt.pf_offline_displaced_jet_hlt_energy[i] = -1;
    }
  }

  int total_ncalojets = mevent->ncalojets(mfv::min_jet_pt);
  nt.ncalojets = int2uchar(total_ncalojets);
  if (total_ncalojets > 100) {
    throw cms::Exception("CheckYourPremises") << "too many calojets in event: " << total_ncalojets;
  }

  // The stored jets (and their indices) are chosen on the nominal pT in every tree; only the pT
  // and energy values change in a variation tree.
  const std::vector<float> calo_pt = calo_jet_variator.varied_pt(*mevent, event.id());
  for (int i = 0; i < mevent->ncalojets(); ++i) {
    if (mevent->calo_jet_pt[i] < mfv::min_jet_pt)
      continue;
    nt.calo_jet_pt[i] = calo_pt[i];
    nt.calo_jet_eta[i] = mevent->calo_jet_eta[i];
    nt.calo_jet_phi[i] = mevent->calo_jet_phi[i];
    nt.calo_jet_energy[i] = calo_jet_variator.is_nominal() ? mevent->calo_jet_energy[i]
                                                           : mevent->calo_jet_energy[i] * calo_pt[i] / mevent->calo_jet_pt[i];

    if (mevent->calo_offline_displaced_jet_hlt_pt.size() > size_t(i)) {
      nt.calo_offline_displaced_jet_hlt_pt[i] = mevent->calo_offline_displaced_jet_hlt_pt[i];
      nt.calo_offline_displaced_jet_hlt_eta[i] = mevent->calo_offline_displaced_jet_hlt_eta[i];
      nt.calo_offline_displaced_jet_hlt_phi[i] = mevent->calo_offline_displaced_jet_hlt_phi[i];
      nt.calo_offline_displaced_jet_hlt_energy[i] = mevent->calo_offline_displaced_jet_hlt_energy[i];
    }
    else {
      assert(mevent->calo_offline_displaced_jet_hlt_pt.size() == 0);
      nt.calo_offline_displaced_jet_hlt_pt[i] = -1;
      nt.calo_offline_displaced_jet_hlt_eta[i] = -1;
      nt.calo_offline_displaced_jet_hlt_phi[i] = -1;
      nt.calo_offline_displaced_jet_hlt_energy[i] = -1;
    }
  }

  nt.gen_pv_x0 = mevent->gen_pv[0];
  nt.gen_pv_y0 = mevent->gen_pv[1];
  nt.gen_pv_z0 = mevent->gen_pv[2];

  for (int i = 0; i < 2; ++i) {
    const double z = mevent->gen_lsp_decay[i*3+2];
    nt.gen_x[i] = mevent->gen_lsp_decay[i*3+0] - mevent->bsx_at_z(z);
    nt.gen_y[i] = mevent->gen_lsp_decay[i*3+1] - mevent->bsy_at_z(z);
    nt.gen_z[i] = z - mevent->bsz;

    nt.gen_lsp_pt[i] = mevent->gen_lsp_pt[i];
    nt.gen_lsp_eta[i] = mevent->gen_lsp_eta[i];
    nt.gen_lsp_phi[i] = mevent->gen_lsp_phi[i];
    nt.gen_lsp_mass[i] = mevent->gen_lsp_mass[i];
  }

  nt.gen_daughters = mevent->gen_daughters;
  nt.gen_daughter_id = mevent->gen_daughter_id;

  nt.gen_bquarks = mevent->gen_bquarks;
  nt.gen_leptons = mevent->gen_leptons;

  nt.gen_jet_ht = mevent->gen_jet_ht();
  nt.gen_jet_ht40 = mevent->gen_jet_ht(40);

  auto gen_matches = [&](const MFVVertexAux& v) { // already xformed
    return
      mag(v.x - nt.gen_x[0], v.y - nt.gen_y[0], v.z - nt.gen_z[0]) < 0.0084 ||
      mag(v.x - nt.gen_x[1], v.y - nt.gen_y[1], v.z - nt.gen_z[1]) < 0.0084;
  };

  edm::Handle<MFVVertexAuxCollection> input_vertices;
  event.getByToken(vertex_token, input_vertices);

  MFVVertexAuxCollection vertices;

  for (const MFVVertexAux& v : *input_vertices) {
    vertices.push_back(xform_vertex(*mevent, v));
  }

  h_nsv->Fill(input_vertices->size(), nt.weight);
  h_nsvsel->Fill(vertices.size(), nt.weight);

  // Skip writing the MiniTree: mainly used for PreSel level studies, that can rely entirely on the h_nsv distribution
  if(no_tree) return;

  //nt.vertices = vertices;

  auto has_track_gen = [](const MFVVertexAux& v, int i) {
    return i >= 0 &&
           i < int(v.track_gen_pdgid.size()) &&
           i < int(v.track_gen_deltapoverp.size()) &&
           i < int(v.track_gen_mother_key.size()) &&
           i < int(v.track_gen_mother_pdgid.size()) &&
           i < int(v.track_gen_b_key.size()) &&
           i < int(v.track_gen_b_pdgid.size());
  };

  auto fill_tk0_gen = [&](const MFVVertexAux& v, int i) {

    if (has_track_gen(v, i)) {
      nt.tk0_gen_pdgid.push_back(v.track_gen_pdgid[i]);
      nt.tk0_gen_deltapoverp.push_back(v.track_gen_deltapoverp[i]);
      nt.tk0_gen_mother_key.push_back(v.track_gen_mother_key[i]);
      nt.tk0_gen_mother_pdgid.push_back(v.track_gen_mother_pdgid[i]);
      nt.tk0_gen_b_key.push_back(v.track_gen_b_key[i]);
      nt.tk0_gen_b_pdgid.push_back(v.track_gen_b_pdgid[i]);
    }
    else {
      nt.tk0_gen_pdgid.push_back(0);
      nt.tk0_gen_deltapoverp.push_back(1e9);
      nt.tk0_gen_mother_key.push_back(-1);
      nt.tk0_gen_mother_pdgid.push_back(0);
      nt.tk0_gen_b_key.push_back(-1);
      nt.tk0_gen_b_pdgid.push_back(0);
    }
  };

  auto fill_tk1_gen = [&](const MFVVertexAux& v, int i) {
    if (has_track_gen(v, i)) {
      nt.tk1_gen_pdgid.push_back(v.track_gen_pdgid[i]);
      nt.tk1_gen_deltapoverp.push_back(v.track_gen_deltapoverp[i]);
      nt.tk1_gen_mother_key.push_back(v.track_gen_mother_key[i]);
      nt.tk1_gen_mother_pdgid.push_back(v.track_gen_mother_pdgid[i]);
      nt.tk1_gen_b_key.push_back(v.track_gen_b_key[i]);
      nt.tk1_gen_b_pdgid.push_back(v.track_gen_b_pdgid[i]);
    }
    else {
      nt.tk1_gen_pdgid.push_back(0);
      nt.tk1_gen_deltapoverp.push_back(1e9);
      nt.tk1_gen_mother_key.push_back(-1);
      nt.tk1_gen_mother_pdgid.push_back(0);
      nt.tk1_gen_b_key.push_back(-1);
      nt.tk1_gen_b_pdgid.push_back(0);
    }
  };

  if (vertices.size() == 1) {
    const MFVVertexAux& v0 = vertices[0];
    nt.nvtx = 1;
    nt.ntk0 = int2uchar(v0.ntracks());
    if (save_tracks)
      for (int i = 0, ie = v0.ntracks(); i < ie; ++i) {
        nt.tk0_qchi2.push_back(v0.track_q(i) * v0.track_chi2[i]);
        nt.tk0_ndof.push_back(v0.track_ndof[i]);
        nt.tk0_vx.push_back(v0.track_vx[i]);
        nt.tk0_vy.push_back(v0.track_vy[i]);
        nt.tk0_vz.push_back(v0.track_vz[i]);
        nt.tk0_px.push_back(v0.track_px[i]);
        nt.tk0_py.push_back(v0.track_py[i]);
        nt.tk0_pz.push_back(v0.track_pz[i]);
        nt.tk0_dxy.push_back(v0.track_dxy[i]);
        nt.tk0_rescale_dxyerr.push_back(v0.track_rescale_dxyerr[i]);
        nt.tk0_dz.push_back(v0.track_dz[i]);
        nt.tk0_inpv.push_back(v0.track_inpv[i]);
        nt.tk0_cov.push_back(v0.track_cov[i]);
        fill_tk0_gen(v0, i);
      }      
    nt.genmatch0 = gen_matches(v0);
    nt.costhtkonlymombs0 = v0.costhmombs(mfv::PTracksOnly);
    nt.costhtksjetsntkmombs0 = v0.costhmombs(mfv::PTracksPlusJetsByNtracks);
    nt.x0 = v0.x;
    nt.y0 = v0.y;
    nt.z0 = v0.z;
    nt.bs2derr0 = v0.bs2derr;
    nt.rescale_bs2derr0 = v0.rescale_bs2derr;
    nt.x1 = nt.y1 = nt.z1 = nt.bs2derr1 = nt.rescale_bs2derr1 = 0;
  }
  else if (vertices.size() >= 2) {
    const MFVVertexAux& v0 = vertices[0];
    const MFVVertexAux& v1 = vertices[1];
    nt.nvtx = int2uchar(int(vertices.size()));
    nt.ntk0 = int2uchar(v0.ntracks());
    nt.ntk1 = int2uchar(v1.ntracks());
    if (save_tracks) {
      for (int i = 0, ie = v0.ntracks(); i < ie; ++i) {
        nt.tk0_qchi2.push_back(v0.track_q(i) * v0.track_chi2[i]);
        nt.tk0_ndof.push_back(v0.track_ndof[i]);
        nt.tk0_vx.push_back(v0.track_vx[i]);
        nt.tk0_vy.push_back(v0.track_vy[i]);
        nt.tk0_vz.push_back(v0.track_vz[i]);
        nt.tk0_px.push_back(v0.track_px[i]);
        nt.tk0_py.push_back(v0.track_py[i]);
        nt.tk0_pz.push_back(v0.track_pz[i]);
        nt.tk0_dxy.push_back(v0.track_dxy[i]);
        nt.tk0_rescale_dxyerr.push_back(v0.track_rescale_dxyerr[i]);
        nt.tk0_dz.push_back(v0.track_dz[i]);
        nt.tk0_inpv.push_back(v0.track_inpv[i]);
        nt.tk0_cov.push_back(v0.track_cov[i]);
        fill_tk0_gen(v0, i);
      }      
      for (int i = 0, ie = v1.ntracks(); i < ie; ++i) {
        nt.tk1_qchi2.push_back(v1.track_q(i) * v1.track_chi2[i]);
        nt.tk1_ndof.push_back(v1.track_ndof[i]);
        nt.tk1_vx.push_back(v1.track_vx[i]);
        nt.tk1_vy.push_back(v1.track_vy[i]);
        nt.tk1_vz.push_back(v1.track_vz[i]);
        nt.tk1_px.push_back(v1.track_px[i]);
        nt.tk1_py.push_back(v1.track_py[i]);
        nt.tk1_pz.push_back(v1.track_pz[i]);
        nt.tk1_dxy.push_back(v1.track_dxy[i]);
        nt.tk1_rescale_dxyerr.push_back(v1.track_rescale_dxyerr[i]);
        nt.tk1_dz.push_back(v1.track_dz[i]);
        nt.tk1_inpv.push_back(v1.track_inpv[i]);
        nt.tk1_cov.push_back(v1.track_cov[i]);
        fill_tk1_gen(v1, i);
      }      
    }
    nt.genmatch0 = gen_matches(v0);
    nt.genmatch1 = gen_matches(v1);
    nt.costhtkonlymombs0 = v0.costhmombs(mfv::PTracksOnly);
    nt.costhtkonlymombs1 = v1.costhmombs(mfv::PTracksOnly);
    nt.costhtksjetsntkmombs0 = v0.costhmombs(mfv::PTracksPlusJetsByNtracks);
    nt.costhtksjetsntkmombs1 = v1.costhmombs(mfv::PTracksPlusJetsByNtracks);
    nt.x0 = v0.x; nt.y0 = v0.y; nt.z0 = v0.z;
    nt.x1 = v1.x; nt.y1 = v1.y; nt.z1 = v1.z;
    nt.bs2derr0 = v0.bs2derr;
    nt.rescale_bs2derr0 = v0.rescale_bs2derr;
    nt.bs2derr1 = v1.bs2derr;
    nt.rescale_bs2derr1 = v1.rescale_bs2derr;
    
  }
  tree->Fill();
}

DEFINE_FWK_MODULE(MFVMiniTreer);
