source platform/setRC.tcl
source platform/global_connect.tcl
global_connect
set ::env(TAP_CELL_NAME) sky130_fd_sc_hd__tapvpwrvgnd_1
source platform/tapcell.tcl
global_connect
source platform/pdn.tcl
pdngen
set_routing_layers -signal met1-met5 -clock met3-met5
set_global_routing_layer_adjustment met1-met5 0.2
place_pins -hor_layers met3 -ver_layers met2
write_def build/floorplan.def
set_dont_use {sky130_fd_sc_hd__lpflow* sky130_fd_sc_hd__probe*}
global_placement -density 0.58 -pad_left 1 -pad_right 1
estimate_parasitics -placement
repair_design
detailed_placement
check_placement -verbose
write_def build/placed.def
estimate_parasitics -placement
clock_tree_synthesis -root_buf sky130_fd_sc_hd__clkbuf_8 \
    -buf_list {sky130_fd_sc_hd__clkbuf_2 sky130_fd_sc_hd__clkbuf_4 sky130_fd_sc_hd__clkbuf_8} \
    -sink_clustering_enable -repair_clock_nets
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
report_cts
repair_timing -setup -hold -hold_margin 0.05
detailed_placement
write_def build/cts.def
pin_access
set_global_routing_layer_adjustment met1 0.55
global_route -guide_file build/route.guide
estimate_parasitics -global_routing
report_worst_slack -max
report_worst_slack -min
repair_antennas -iterations 4 -ratio_margin 15
filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}
global_connect
check_placement -verbose
write_db build/grt.odb
detailed_route -drc_report_iter_step 1 -output_drc build/route.drc -verbose 1
write_db build/initial.odb
