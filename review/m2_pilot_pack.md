# M2 Pilot Pack - calibration only (not measured)

Read `REVIEWER_GUIDE.md` first. Edit the matching cells in the CSV sheet; this file is only for reading.
Rows are in random order. Several items may target the same requirement; judge each item on its own.

## P01 - `SKB-FUNC-02`
- **Spec (skb_datasheet.pdf p.1):** "The output data and last flag must remain stable while m_valid is high and m_ready is low."
- **requirement:** The output data and last flag must remain stable while m_valid is high and m_ready is low.
- **fault_model:** m_valid high and m_ready low, output data and last flag change
- **coverage_item:** cp_stable_data: one bin per stable data value
- **stimulus:** m_valid high, m_ready low, output data and last flag
- **observation:** AXI-Lite R channel rdata, R channel rlast
- **check:** stable data check: rdata == stable data value, rlast == 1
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## P02 - `SKB-FUNC-02`
- **Spec (skb_datasheet.pdf p.1):** "The output data and last flag must remain stable while m_valid is high and m_ready is low."
- **requirement:** Output data and last flag must remain stable during an output stall.
- **fault_model:** m_data or m_last changes before the pending output beat is accepted
- **coverage_item:** cover multi-cycle output stalls with both m_last values
- **stimulus:** send input beats with different data and last flags while holding m_ready low, then release the stall
- **observation:** clk, rst_n, m_valid, m_ready, m_data and m_last
- **check:** outside reset, if m_valid is high and m_ready is low at a rising clock edge, m_data and m_last must remain unchanged at the next rising clock edge
- **signoff:** stall coverage reached for both last flag values in every final regression seed; stability checks pass on the clean design; applicable data or last corruption mutants are detected
- **waiver:** (none)

## P03 - `SKB-FUNC-01`
- **Spec (skb_datasheet.pdf p.1):** "Once m_valid is asserted, it must remain asserted until an output handshake occurs."
- **requirement:** Once m_valid is asserted, it must remain asserted until an output handshake occurs.
- **fault_model:** m_valid is asserted but dropped or reset to 0 during the handshake.
- **coverage_item:** cp_m_valid: one bin per cycle where m_valid is asserted
- **stimulus:** m_valid asserted, then observe m_valid state
- **observation:** AXI-Lite M channel m_valid
- **check:** m_valid check: m_valid == 1 during asserted state
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## P04 - `SKB-RST-01`
- **Spec (skb_datasheet.pdf p.1):** "The m_valid output must be low while reset is asserted."
- **requirement:** The m_valid output must be low while reset is asserted.
- **fault_model:** Incorrect reset signal; m_valid output should not be asserted during reset.
- **coverage_item:** cp_m_valid: one bin per m_valid output
- **stimulus:** Reset signal asserted, m_valid output should not be asserted
- **observation:** AXI-Lite M channel m_valid
- **check:** m_valid check: m_valid == 0 when reset is asserted
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## P05 - `SKB-RST-01`
- **Spec (skb_datasheet.pdf p.1):** "The m_valid output must be low while reset is asserted."
- **requirement:** Output valid must be low while reset is asserted.
- **fault_model:** m_valid remains asserted or becomes asserted during reset
- **coverage_item:** cover reset assertion when the buffer is empty and when an output beat is pending
- **stimulus:** assert rst_n low on an empty buffer and repeat while a valid output beat is stalled
- **observation:** rst_n and m_valid
- **check:** after asynchronous reset propagation, m_valid must be zero throughout the active reset interval
- **signoff:** both reset scenarios covered in every final regression seed; reset check passes on the clean design; applicable reset-related mutants are detected
- **waiver:** (none)

## P06 - `SKB-FUNC-01`
- **Spec (skb_datasheet.pdf p.1):** "Once m_valid is asserted, it must remain asserted until an output handshake occurs."
- **requirement:** Output valid must remain asserted until an output handshake occurs.
- **fault_model:** m_valid deasserts prematurely while the output is stalled
- **coverage_item:** cover an asserted m_valid followed by multiple stalled cycles and an output handshake
- **stimulus:** accept an input beat, hold m_ready low for several cycles, then assert m_ready
- **observation:** clk, rst_n, m_valid and m_ready
- **check:** outside reset, if m_valid is high and m_ready is low at a rising clock edge, m_valid must remain high at the next rising clock edge
- **signoff:** stall and handshake coverage reached in every final regression seed; assertion passes on the clean design; applicable premature-valid-drop mutants are detected
- **waiver:** (none)
