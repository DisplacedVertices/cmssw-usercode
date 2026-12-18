# to capture all of the printouts, run via:
#
# (set -o pipefail; ./runAll.sh |& tee 2026_12_11_all_TM_values.txt)

set -e
trap 'printf "FAILED (exit %d) at %s:%d: %s\n" "$?" "$0" "$LINENO" "$BASH_COMMAND" >&2' ERR

echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_ggh.py 55"
python robust_uncerts_mm_1vtx_newmctm_ggh.py 55
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_ggh.py 40"
python robust_uncerts_mm_1vtx_newmctm_ggh.py 40
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_ggh.py 15"
python robust_uncerts_mm_1vtx_newmctm_ggh.py 15
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_vh.py 55"
python robust_uncerts_mm_1vtx_newmctm_vh.py 55
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_vh.py 40"
python robust_uncerts_mm_1vtx_newmctm_vh.py 40
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_vh.py 15"
python robust_uncerts_mm_1vtx_newmctm_vh.py 15
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_stop_dd.py 0200"
python robust_uncerts_mm_1vtx_newmctm_stop_dd.py 0200
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_stop_dd_highpt.py 0400"
python robust_uncerts_mm_1vtx_newmctm_stop_dd_highpt.py 0400
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_stop_dd_highpt.py 0800"
python robust_uncerts_mm_1vtx_newmctm_stop_dd_highpt.py 0800
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_stop_bb.py 0200"
python robust_uncerts_mm_1vtx_newmctm_stop_bb.py 0200
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_stop_bb_highpt.py 0400"
python robust_uncerts_mm_1vtx_newmctm_stop_bb_highpt.py 0400
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_stop_bb_highpt.py 0800"
python robust_uncerts_mm_1vtx_newmctm_stop_bb_highpt.py 0800
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_neu.py 0200"
python robust_uncerts_mm_1vtx_newmctm_neu.py 0200
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_neu.py 0400"
python robust_uncerts_mm_1vtx_newmctm_neu.py 0400
echo -e "\n=================================\npython robust_uncerts_mm_1vtx_newmctm_neu.py 0800"
python robust_uncerts_mm_1vtx_newmctm_neu.py 0800

python trackmover_summary.py "template_trackmover_sf.csv" --model "ggH" trackmover_ggh_m*csv
python trackmover_summary.py "template_trackmover_sf.csv" --model "VH" trackmover_vh_m*csv
python trackmover_summary.py "template_trackmover_sf.csv" --model "stop->dd" trackmover_stop_dd*_m*.csv
python trackmover_summary.py "template_trackmover_sf.csv" --model "stop->bb" trackmover_stop_bb*_m*.csv
python trackmover_summary.py "template_trackmover_sf.csv" --model "neu->tbs" trackmover_neu_m*csv
