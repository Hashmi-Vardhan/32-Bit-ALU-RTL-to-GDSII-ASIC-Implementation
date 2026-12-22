`timescale 1ns/1ps
`default_nettype none
module alu32 (
    input  wire        clk,
    input  wire        rst,
    input  wire [31:0] a, b,
    input  wire [2:0]  op,
    output reg  [31:0] result
);
    localparam ADD = 3'd0, SUB = 3'd1, AND_OP = 3'd2, OR_OP = 3'd3,
               XOR_OP = 3'd4, SLL = 3'd5, BUBBLE = 3'd7;

    reg [31:0] a_q, b_q;
    reg [2:0] op_q;
    reg [31:0] next_result;

    // Reuse one adder. For SUB, add the two's complement of B.
    wire subtract = (op_q == SUB);
    wire [31:0] rhs = b_q ^ {32{subtract}};
    wire [31:0] sum = a_q + rhs + {31'b0, subtract};

    always @* begin
        case (op_q)
            ADD, SUB: next_result = sum;
            AND_OP:   next_result = a_q & b_q;
            OR_OP:    next_result = a_q | b_q;
            XOR_OP:   next_result = a_q ^ b_q;
            SLL:      next_result = a_q << b_q[4:0];
            default:  next_result = 32'b0;
        endcase
    end

    // One-cycle latency. Reset flushes the opcode so operand flops need no reset.
    always @(posedge clk) begin
        a_q <= a;
        b_q <= b;
        op_q <= rst ? BUBBLE : op;
        result <= rst ? 32'b0 : next_result;
    end
endmodule
`default_nettype wire
