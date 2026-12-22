`timescale 1ns/1ps
module tb_alu32;
    `include "count.vh"
    reg clk = 0;
    reg rst;
    reg [31:0] a, b, expected;
    reg [2:0] op;
    wire [31:0] result;
    reg [103:0] vectors [0:N-1];
    integer i;
    alu32 dut (.clk(clk), .rst(rst), .a(a), .b(b), .op(op), .result(result));
    always #5 clk = ~clk;

    initial begin
        $readmemh("build/vectors.hex", vectors);
        if ($test$plusargs("trace")) begin
            $dumpfile("build/alu32.vcd");
            $dumpvars(1, tb_alu32);
        end
        for (i = 0; i < N; i = i + 1) begin
            @(negedge clk);
            rst = vectors[i][100];
            op = vectors[i][98:96];
            {a, b, expected} = vectors[i][95:0];
            @(posedge clk);
            #1;
            if ((^expected === 1'bx) || result !== expected)
                $fatal(1, "cycle %0d expected %h got %h, previous vector %h",
                       i, expected, result, vectors[i-1]);
            if (i == 14 && $test$plusargs("trace")) $dumpoff;
        end
        $display("PASS %0d checked cycles, including 10000 random requests", N);
        $finish;
    end
endmodule
