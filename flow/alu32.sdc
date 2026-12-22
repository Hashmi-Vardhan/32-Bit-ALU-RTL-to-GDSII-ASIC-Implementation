create_clock -name core -period 10.0 [get_ports clk]
set_clock_uncertainty -setup 0.20 [get_clocks core]
set_clock_uncertainty -hold 0.05 [get_clocks core]
set data_inputs [all_inputs -no_clock]
set_input_delay -clock core -max 1.5 $data_inputs
set_input_delay -clock core -min 0.5 $data_inputs
set_input_transition 0.10 [all_inputs]
set_output_delay -clock core -max 1.5 [all_outputs]
set_output_delay -clock core -min -0.1 [all_outputs]
set_load 0.02 [all_outputs]
