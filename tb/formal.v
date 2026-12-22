// Verify the pipeline relation for two arbitrary input cycles from arbitrary state.
module proof(input clk, rst, input [31:0] a, b, input [2:0] op, output mismatch);
    wire [31:0] result;
    alu32 dut(clk, rst, a, b, op, result);
    reg [31:0] model_q, expected;
    always @(posedge clk) begin
        if (rst)
            model_q <= 0;
        else case (op)
            0: model_q <= a + b;
            1: model_q <= a - b;
            2: model_q <= a & b;
            3: model_q <= a | b;
            4: model_q <= a ^ b;
            5: model_q <= a << b[4:0];
            default: model_q <= 0;
        endcase
        expected <= rst ? 0 : model_q;
    end
    assign mismatch = (result != expected);
endmodule
