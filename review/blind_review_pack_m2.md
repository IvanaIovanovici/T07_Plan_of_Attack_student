# M2 Blind Review Pack ? Topic 7 (Plan of Attack)

Instructions for the blind reviewer (external team):
- Review each of the 21 verification-plan rows below against its original specification requirement.
- Record per-field statuses (`accepted`, `edited`, or `rejected`) and semicolon-separated `edited_fields` in `review/review_m2_blank.csv`, then save as `review/review_m2.csv`.
- **Important:** Confidence flags are intentionally omitted from this pack to keep the review strictly blind.

## TMR-VP-01 (`TMR-FUNC-102` ? TMR / function)
- **Original spec quote (tmr_datasheet.pdf p.1):** "The counter starts from LOAD.VALUE when CTRL.EN changes from 0 to 1."
- **requirement:** The counter starts from the value specified by CTRL.EN when it transitions from 0 to 1.
- **fault_model:** Counter does not start at the expected value upon EN changing from 0 to 1.
- **coverage_item:** cp_tmr_counter_start, bins [LOAD.VALUE, CTRL.EN=1]
- **stimulus:** Write LOAD.VALUE to CTRL.EN and observe counter starting from that value.
- **observation:** Counter starts from the specified value when EN changes from 0 to 1.
- **check:** Scoreboard comparison shows no discrepancy between expected and observed values.
- **signoff:** Cover bins [LOAD.VALUE, CTRL.EN=1] hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; counter loading cannot be verified on the register block alone.

## TMR-VP-02 (`TMR-TIM-103` ? TMR / timing)
- **Original spec quote (tmr_datasheet.pdf p.1):** "When CTRL.PRESCALE_EN is 0, the counter decrements once per clock cycle."
- **requirement:** When CTRL.PRESCALE_EN is 0, the counter decrements once per clock cycle.
- **fault_model:** The counter should not decrement when PRESCALE_EN is 0.
- **coverage_item:** cp_tmr_ctrl_prescale_en
- **stimulus:** Write CTRL.PRESCALE_EN to 0 and observe the counter behavior.
- **observation:** Counter decrements once per clock cycle.
- **check:** Compare expected counter value with actual counter value on the scoreboard.
- **signoff:** Cover bins hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; counter decrement cannot be verified.

## TMR-VP-03 (`TMR-TIM-104` ? TMR / timing)
- **Original spec quote (tmr_datasheet.pdf p.1):** "When CTRL.PRESCALE_EN is 1, the counter decrements once every PRESCALE.DIV + 1 clock cycles."
- **requirement:** When CTRL.PRESCALE_EN is 1, the counter decrements once every PRESCALE.DIV + 1 clock cycles.
- **fault_model:** Counter underflows when PRESCALE_EN is 1 and PRESCALE.DIV + 1 clock cycles are not met.
- **coverage_item:** cp_tmr_pre_scale_en_div
- **stimulus:** Write CTRL.PRESCALE_EN to 1, write PRESCALE.DIV to the appropriate value.
- **observation:** Counter decrements once every PRESCALE.DIV + 1 clock cycles as expected.
- **check:** Scoreboard comparison: Counter status matches expected behavior.
- **signoff:** Cover bins hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: DIV+1 rule is approved, but prescaled counter decrement cannot be verified without the counter core.

## TMR-VP-04 (`TMR-FUNC-106` ? TMR / function)
- **Original spec quote (tmr_datasheet.pdf p.1):** "When the counter reaches zero, IRQ_STAT.EXPIRE is set."
- **requirement:** When the counter reaches zero, IRQ_STAT.EXPIRE is set.
- **fault_model:** Counter overflow (wraps around to zero)
- **coverage_item:** cp_tmr_counter_wrap
- **stimulus:** Write CTRL.EN = 1 and LOAD.VALUE = 0x00000000
- **observation:** IRQ_STAT.EXPIRE is set
- **check:** Check if IRQ_STAT.EXPIRE matches expected value (0 or 1)
- **signoff:** Cover bins hit: cp_tmr_counter_wrap[0], cp_tmr_counter_wrap[1]; No check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; end-to-end expiry event generation at zero cannot be verified.

## TMR-VP-05 (`TMR-FUNC-107` ? TMR / function)
- **Original spec quote (tmr_datasheet.pdf p.1):** "When CTRL.PERIODIC is 1, the counter reloads LOAD.VALUE after it reaches zero."
- **requirement:** When CTRL.PERIODIC is 1, the counter reloads LOAD.VALUE after it reaches zero.
- **fault_model:** The counter does not reload LOAD.VALUE when CTRL.PERIODIC is 1.
- **coverage_item:** cp_tmr_per_periodic
- **stimulus:** Write CTRL.PERIODIC to 1 and write LOAD.VALUE to a non-zero value.
- **observation:** Load VALUE should be reloaded after the counter reaches zero.
- **check:** The counter reloads LOAD.VALUE when CTRL.PERIODIC is 1.
- **signoff:** All bins of cp_tmr_per_periodic hit, and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; periodic reload behaviour cannot be verified.

## TMR-VP-06 (`TMR-FUNC-108` ? TMR / function)
- **Original spec quote (tmr_datasheet.pdf p.1):** "When CTRL.PERIODIC is 0, the counter stops at zero and STATUS.IDLE becomes 1."
- **requirement:** When CTRL.PERIODIC is 0, the counter stops at zero and STATUS.IDLE becomes 1.
- **fault_model:** The counter continues to increment indefinitely when CTRL.PERIODIC is 0.
- **coverage_item:** cp_tmr_ctrl_periodic_0
- **stimulus:** Write CTRL.PERIODIC = 0 to the CTRL register.
- **observation:** STATUS.IDLE should be observed as 1 after writing CTRL.PERIODIC = 0.
- **check:** The counter value should not increment when STATUS.IDLE is 1.
- **signoff:** Cover bins hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; one-shot stop-at-zero behaviour cannot be verified.

## TMR-VP-07 (`TMR-FUNC-109` ? TMR / function)
- **Original spec quote (tmr_datasheet.pdf p.1):** "The irq output is high whenever an IRQ_STAT bit and the matching IRQ_EN bit are both 1."
- **requirement:** The interrupt signal (IRQ) is asserted when both the Interrupt Status (IRQ_STAT) bit and the corresponding Enable (IRQ_EN) bit are set to 1.
- **fault_model:** A hardware bug where the IRQ output does not correctly reflect the state of both the IRQ_STAT and IRQ_EN bits.
- **coverage_item:** cp_tmr_irq_stat, cp_tmr_irq_en
- **stimulus:** Write the value 1 to the IRQ_STAT bit and the corresponding IRQ_EN bit in the registers.
- **observation:** The interrupt signal (IRQ) should be high.
- **check:** A scoreboard check that verifies the state of both bits before asserting the interrupt signal.
- **signoff:** Cover bins for cp_tmr_irq_stat and cp_tmr_irq_en hit, with no check failures.
- **waiver:** null

## TMR-VP-08 (`TMR-REG-110` ? TMR / register)
- **Original spec quote (tmr_datasheet.pdf p.1):** "Writing 1 to an IRQ_STAT bit clears it; writing 0 to it has no effect."
- **requirement:** Writing 1 to the IRQ_STAT bit clears it, while writing 0 has no effect.
- **fault_model:** The hardware may not correctly clear the IRQ_STAT bit when written with 1.
- **coverage_item:** cp_tmr_irq_stat_clear
- **stimulus:** Write 1 to the IRQ_STAT bit and observe if it is cleared; write 0 to the IRQ_STAT bit and observe if it has no effect.
- **observation:** The IRQ_STAT bit was observed to be cleared when written with 1, but not affected by writing 0.
- **check:** A scoreboard check should show that the IRQ_STAT bit is correctly cleared when set to 1.
- **signoff:** Cover bins for cp_tmr_irq_stat_clear hit and no check failures.
- **waiver:** null

## TMR-VP-09 (`TMR-REG-111` ? TMR / register)
- **Original spec quote (tmr_datasheet.pdf p.1):** "If hardware sets an IRQ_STAT bit in the same cycle as software clears it, the bit stays set."
- **requirement:** If hardware sets an IRQ_STAT bit in the same cycle as software clears it, the bit stays set.
- **fault_model:** The hardware incorrectly toggles the IRQ_STAT bit when both conditions are met.
- **coverage_item:** cp_tmr_irq_stat_cycle_match
- **stimulus:** Software writes to LOAD (VALUE) and hardware sets IRQ_STAT in the same cycle.
- **observation:** IRQ_STAT remains set after software clears it.
- **check:** The scoreboard shows that the bit is toggled incorrectly when both conditions are met.
- **signoff:** All cover bins hit, no check failures.
- **waiver:** null

## TMR-VP-10 (`TMR-REG-114` ? TMR / register)
- **Original spec quote (tmr_datasheet.pdf p.1):** "Writes to read-only registers are ignored and answered with OKAY."
- **requirement:** Writes to read-only registers are ignored and answered with OKAY.
- **fault_model:** The TMR-Lite v1.0 IP block incorrectly handles write operations to read-only registers, ignoring the write requests instead of returning an error.
- **coverage_item:** cp_tmr_read_only_reg_write
- **stimulus:** AXI-Lite register writes to read-only registers (CTRL, LOAD, PRESCALE, STATUS) are ignored and answered with OKAY.
- **observation:** The TMR-Lite v1.0 IP block does not return an error when attempting to write to read-only registers.
- **check:** The scoreboard shows no errors related to the read-only register writes.
- **signoff:** All cover bins for read-only register writes have been hit, and there are no check failures.
- **waiver:** null

## TMR-VP-11 (`TMR-ERR-117` ? TMR / error)
- **Original spec quote (tmr_datasheet.pdf p.1):** "An access to an unmapped address is answered with SLVERR."
- **requirement:** An AXI-Lite write to an unmapped address results in a SLVERR.
- **fault_model:** A write to an unmapped address triggers the slave interface's error response.
- **coverage_item:** cp_tmr_unmapped_addr
- **stimulus:** AXI-Lite register writes to unmapped addresses.
- **observation:** SLVERR signal on the AXI-Lite slave interface.
- **check:** Scoreboard comparison showing SLVERR is triggered when an unmapped address is accessed.
- **signoff:** Cover bins for unmapped addresses hit, and no check failures.
- **waiver:** null

## TMR-VP-12 (`TMR-REG-120` ? TMR / register)
- **Original spec quote (tmr_datasheet.pdf p.1):** "The byte strobes select which bytes of a register a write changes."
- **requirement:** The byte strobes in the TMR-Lite v1.0 IP block select which bytes of a register a write changes.
- **fault_model:** A byte strobe error would cause incorrect data to be written into the register.
- **coverage_item:** cp_tmr_byte_strobe
- **stimulus:** AXI-Lite writes to the TMR registers with specific byte strobes.
- **observation:** The write operation correctly selects and updates the specified bytes of the register.
- **check:** A scoreboard check verifies that all bytes are updated as expected.
- **signoff:** Cover bins for byte strobes hit, no SVA failures.
- **waiver:** null

## TMR-VP-13 (`TMR-RST-01` ? TMR / reset)
- **Original spec quote (tmr_datasheet.pdf p.1):** "All registers hold their reset values while rst_n is low."
- **requirement:** All registers hold their reset values while rst_n is low.
- **fault_model:** The registers do not retain their reset values when rst_n is low.
- **coverage_item:** cp_tmr_reset_value
- **stimulus:** rst_n = 0, all other signals are high and stable.
- **observation:** All registers show their reset values.
- **check:** scoreboard comparison: All registers' reset values match the expected reset values.
- **signoff:** cover bins hit for cp_tmr_reset_value with zero check failures.
- **waiver:** null

## SKB-VP-01 (`SKB-FUNC-01` ? SKB / function)
- **Original spec quote (skb_datasheet.pdf p.1):** "Once m_valid is high, it stays high until a clock edge where m_ready is high."
- **requirement:** Once m_valid is asserted, it must remain asserted until an output handshake occurs.
- **fault_model:** m_valid remains asserted indefinitely without a valid and ready handshake.
- **coverage_item:** cp_skb_m_valid_stable
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n sequence driving this requirement
- **observation:** s_ready, m_valid, m_data sampled at clock edges
- **check:** SVA assertion checking for m_valid stability
- **signoff:** cover bins hit and zero check failures
- **waiver:** null

## SKB-VP-02 (`SKB-FUNC-02` ? SKB / function)
- **Original spec quote (skb_datasheet.pdf p.1):** "While m_valid is high and m_ready is low, m_data and m_last do not change."
- **requirement:** The output data and last flag must remain stable while m_valid is high and m_ready is low.
- **fault_model:** A change in the output data or last flag when m_valid is high and m_ready is low.
- **coverage_item:** cp_skb_data_stable, cp_skb_last_flag_stable
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready, m_valid, m_data, m_last
- **check:** SVA assertion checking for data and last flag stability
- **signoff:** cover bins hit and zero check failures
- **waiver:** null

## SKB-VP-03 (`SKB-FUNC-128` ? SKB / function)
- **Original spec quote (skb_datasheet.pdf p.1):** "Every beat accepted on the input appears exactly once on the output, in the order it was accepted."
- **requirement:** Every beat accepted on the input stream must appear exactly once on the output stream, in the order it was received.
- **fault_model:** A beat is incorrectly dropped or duplicated during the buffer's operation.
- **coverage_item:** cp_skb_beat_order and bins proving each beat appears only once
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n sequence driving this requirement
- **observation:** s_ready, m_valid, m_data, or m_last sampled at clock edges
- **check:** SVA assertion checking for beat duplication and missing
- **signoff:** cover bins hit and zero check failures
- **waiver:** null

## SKB-VP-04 (`SKB-FUNC-130` ? SKB / function)
- **Original spec quote (skb_datasheet.pdf p.1):** "The m_last flag of an output beat equals the s_last flag of the same input beat."
- **requirement:** The m_last flag of an output beat must equal the s_last flag of the same input beat.
- **fault_model:** A mismatch between the m_last and s_last flags in consecutive beats indicates a buffer overflow or underflow.
- **coverage_item:** cp_skb_m_last_s_last, bins proving multiple instances of m_last != s_last
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n sequence driving this requirement
- **observation:** m_ready sampled as high when the corresponding s_last is asserted.
- **check:** SVA assertion: `assert @(posedge clk) (m_ready == s_valid && m_last == s_last);
- **signoff:** cover bins hit and zero check failures, no violations of requirement found.
- **waiver:** null

## SKB-VP-05 (`SKB-RST-01` ? SKB / reset)
- **Original spec quote (skb_datasheet.pdf p.1):** "m_valid is low while rst_n is low."
- **requirement:** The m_valid output must be low while reset is asserted.
- **fault_model:** A rising clock edge triggers the handshake, but the reset signal remains high during this time.
- **coverage_item:** cp_skb_reset_m_valid_low
- **stimulus:** rst_n = 0; s_ready = 1; m_ready = 1; s_data = 'b0'; s_last = 1;
- **observation:** m_valid sampled at clock edges should be low.
- **check:** SVA assertion: `ifdef CHECK_RESET_M_VALID_LOW` assert (m_valid == 0); `endif
- **signoff:** Cover bins hit and zero check failures.
- **waiver:** null

## SKB-VP-06 (`SKB-FUNC-134` ? SKB / function)
- **Original spec quote (skb_datasheet.pdf p.1):** "s_ready is low when two beats are stored."
- **requirement:** s_ready should be low when two beats are stored.
- **fault_model:** The s_ready signal remains high even after two beats have been successfully written to the buffer.
- **coverage_item:** cp_skb_store_two_beats
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready
- **check:** SVA assertion: `if (m_ready && s_valid && s_last) assert !m_ready;
- **signoff:** cover bins hit and zero check failures.
- **waiver:** null

## SKB-VP-07 (`SKB-TIM-136` ? SKB / timing)
- **Original spec quote (skb_datasheet.pdf p.1):** "A beat accepted while the buffer is empty is presented on the output in the next clock cycle."
- **requirement:** A beat accepted while the buffer is empty is presented on the output in the next clock cycle.
- **fault_model:** Buffer overflow or underflow during stream processing.
- **coverage_item:** cp_skb_empty_buffer, bin_empty_buffer
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready, m_valid, m_data, m_last
- **check:** SVA assertion on buffer overflow/underflow detection
- **signoff:** cover bins hit and zero check failures
- **waiver:** null

## SKB-VP-08 (`SKB-FUNC-139` ? SKB / function)
- **Original spec quote (skb_datasheet.pdf p.1):** "s_ready is high when fewer than two beats are stored."
- **requirement:** s_ready should be high only when fewer than two beats are stored.
- **fault_model:** The s_ready signal is incorrectly asserted when more than one beat is present in the buffer.
- **coverage_item:** cp_skb_store_count
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready, m_valid, m_data, m_last
- **check:** SVA assertion `assert (m_ready && s_valid && !s_last) assert (m_ready && s_valid && !s_last);'
- **signoff:** cover bins hit and zero check failures
- **waiver:** null
