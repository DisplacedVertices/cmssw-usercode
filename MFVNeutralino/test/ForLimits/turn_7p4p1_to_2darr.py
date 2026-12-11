from __future__ import print_function
from __future__ import absolute_import
import math
import numpy as np

import script_configs as config # everything hard-coded goes into config
import helper_PyStorage_objects as sth
import uncerts_trigger as trig_unc # Python dictionaries
import uncerts_trigger_patch as trig_unc_patch # Extrapolation pack
import nuisance_configs as ns_conf


"""
-Make nuisance tables for 4 processes (based on total_uncerts of trigger_uncerts, which is the 7.4.1 summary,
 without its JER component; see total_uncerts_no_jer below.)
-Save information as pickles (check pickles can be re-read)
"""


proc_nm = set([
    "mfv_neu",
    "mfv_stopbbarbbar",
    "mfv_stopdbardbar",
    "ggHToSSTodddd",])
is_percent = False
x_unit = "mm"
y_unit = "GeV"

# output_str = """""" # Defunct method: write output to .txt
# save_loc = "7p4p1_trigger_unc.txt" # For manual
pickle_prefix = ns_conf.pickle_prefixes["disp_trig_uncerts"]

# The calo-jet JER now has its own nuisance (calojet_jer: calo jets smeared with 2 sigma_JER and
# 2 s_JER - 1, from the MiniTree variation trees), which replaces the JER component of the trigger
# uncertainty. uncerts_trigger.py stores the total and its components but not the rule that combined
# them (the total is not their plain quadrature sum), so the JER part is removed in quadrature, using
# the larger of jer_up and jer_dn. It is zero for most points and below 0.7% for 90% of them.
# The values in uncerts_trigger_patch.py come without components and are left as they are.
total_uncerts_no_jer = dict(
    (k, math.sqrt(max(v ** 2 - max(trig_unc.jer_up_uncerts[k], trig_unc.jer_dn_uncerts[k]) ** 2, 0.)))
    for k, v in trig_unc.total_uncerts.items())



for p in proc_nm:

    x_vals = []
    y_vals = []

    x_vals, y_vals = sth.collect_xyvals_from_namearr(p, total_uncerts_no_jer.keys(), x_unit, y_unit, debug_mode=True, nbins=3)
    
    
    ntab = sth.NuisanceTable(p, x_vals, x_unit, y_vals, y_unit, as_percent=is_percent, years=set(["2016", "2016APV", "2017", "2018"]))
    ntab.add_dictionary(total_uncerts_no_jer, debug_mode=False)
    ntab.add_dictionary(trig_unc_patch.total_uncerts_patch, debug_mode=False)


    # Mess around with object
    ntab.get_point("2017", x_val=1.01, y_val=401, x_unit="mm", use_log=False, debug_mode=True)

    point_from_fn = ntab.get_point_from_fn("mfv_neu_tau010000um_M0400_2018", debug_mode=True)
    print("Searching mfv_neu_tau010000um_M0400_2018 returned", point_from_fn)

    
    if False:
        print("\nSummary of", p)
        print(ntab.pretty_print_diagnostics())
        print("\n\n")

    ntab.save_pickle(pickle_prefix)

    # output_str += str(ntab.proc) + " = " + ntab.pretty_print_diagnostics() + "\n\n\n"


# Check if pickling is right
for p in proc_nm:
    ntab = sth.NuisanceTable(proc=p, pickle_loc=pickle_prefix)
    print("Successfully reconstructed:", ntab.proc)

    if True:
        print("\nSummary of", p)
        print(ntab.pretty_print_diagnostics())
        print("\n\n")



#out_file = open(save_loc, "w")
#out_file.write(output_str)
#out_file.close()


