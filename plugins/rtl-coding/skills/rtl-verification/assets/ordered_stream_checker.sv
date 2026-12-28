// Simulation only. Sample synchronous reset before traffic. No empty bypass.
// Count across resets, cancel all pending items on reset, never assume progress.
module ordered_stream_checker #(
  parameter int unsigned WIDTH = 8
) (
  input  logic             clk_i,
  input  logic             rst_i,
  input  logic             in_valid_i,
  input  logic             in_ready_i,
  input  logic [WIDTH-1:0] in_word_i,
  input  logic             out_valid_i,
  input  logic             out_ready_i,
  input  logic [WIDTH-1:0] out_word_i,
  output logic [63:0]      accepted_o,
  output logic [63:0]      delivered_o,
  output logic [63:0]      pending_o,
  output logic [63:0]      canceled_o
);

  logic [WIDTH-1:0] expected[$];
  logic stalled;
  bit initialized;
  longint unsigned cycle;

  initial begin
    assert (WIDTH > 0) else $fatal(1, "WIDTH must be positive");
  end

  // One monitor owns the queue. Blocking updates preserve the order of events
  // within a sample. Read totals on a later edge, away from this process.
  initial begin
    accepted_o  = '0;
    delivered_o = '0;
    pending_o   = '0;
    canceled_o  = '0;
    forever begin
      @(posedge clk_i);
      if ($isunknown(rst_i)) $fatal(1, "UNKNOWN_RESET cycle=%0d", cycle);
      if (rst_i) begin
        initialized = 1'b1;
        canceled_o  = canceled_o + pending_o;
        pending_o   = '0;
        expected.delete();
        stalled = 1'b0;
      end else begin
        if (!initialized) $fatal(1, "MISSING_RESET cycle=%0d", cycle);
        if ($isunknown({in_valid_i, in_ready_i, out_valid_i, out_ready_i})) begin
          $fatal(1, "UNKNOWN_CONTROL cycle=%0d", cycle);
        end
        if (stalled && !out_valid_i) $fatal(1, "WITHDRAWN_OFFER cycle=%0d", cycle);
        if (out_valid_i) begin
          if (expected.size() == 0) begin
            $fatal(1, "UNEXPECTED_OUTPUT cycle=%0d got=%h", cycle, out_word_i);
          end else if (out_word_i !== expected[0]) begin
            $fatal(1, "WORD_MISMATCH cycle=%0d expected=%h got=%h", cycle, expected[0], out_word_i);
          end
          if (out_ready_i) begin
            void'(expected.pop_front());
            delivered_o = delivered_o + 64'd1;
            pending_o   = pending_o - 64'd1;
          end
        end
        stalled = out_valid_i && !out_ready_i;
        if (in_valid_i && $isunknown(in_word_i)) $fatal(1, "UNKNOWN_INPUT cycle=%0d", cycle);
        if (in_valid_i && in_ready_i) begin
          expected.push_back(in_word_i);
          accepted_o = accepted_o + 64'd1;
          pending_o  = pending_o + 64'd1;
        end
      end
      cycle = cycle + 64'd1;
    end
  end
endmodule
