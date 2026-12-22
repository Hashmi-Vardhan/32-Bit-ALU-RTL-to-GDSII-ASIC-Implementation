set_propagated_clock [all_clocks]
source platform/setRC.tcl
set_routing_layers -signal met1-met5 -clock met3-met5
remove_fillers
repair_antennas -iterations 1
filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}
global_connect
check_placement -verbose
detailed_route -drc_report_iter_step 1 -output_drc build/route.drc -verbose 1
puts "DRC markers: [detailed_route_num_drvs]"
puts "Routed: [design_is_routed]"
check_antennas -report_file build/antenna.rpt
write_def build/alu32.def
write_db build/alu32.odb
write_verilog -remove_cells {sky130_fd_sc_hd__fill_* sky130_fd_sc_hd__tapvpwrvgnd_*} build/routed.v
write_cdl -masters platform/cdl/sky130hd.cdl build/alu32.cdl
define_process_corner -ext_model_index 0 X
extract_parasitics -ext_model_file platform/rcx_patterns.rules
write_spef build/alu32.spef
read_spef build/alu32.spef
report_checks -path_delay max -format full_clock_expanded -digits 4 > reports/setup.rpt
report_checks -path_delay min -format full_clock_expanded -digits 4 > reports/hold.rpt
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns -max
report_tns -min
report_design_area
report_check_types -max_slew -max_capacitance -violators
check_setup -verbose
check_power_grid -net VDD
check_power_grid -net VSS
