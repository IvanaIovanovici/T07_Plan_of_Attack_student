# M2 Blind Review Pack - Topic 7 (Plan of Attack)

Read `REVIEWER_GUIDE.md` first. Edit the matching cells in the CSV sheet; this file is only for reading.
Rows are in random order. Several items may target the same requirement; judge each item on its own.

## R01 - `SKB-RST-01`
- **Spec (skb_datasheet.pdf p.1):** "The m_valid output must be low while reset is asserted."
- **requirement:** The m_valid output must be low while reset is asserted.
- **fault_model:** A rising clock edge triggers the handshake, but the reset signal remains high during this time.
- **coverage_item:** cp_skb_reset_m_valid_low
- **stimulus:** rst_n = 0; s_ready = 1; m_ready = 1; s_data = 'b0'; s_last = 1;
- **observation:** m_valid sampled at clock edges should be low.
- **check:** SVA assertion: `ifdef CHECK_RESET_M_VALID_LOW` assert (m_valid == 0); `endif
- **signoff:** Cover bins hit and zero check failures.
- **waiver:** (none)

## R02 - `SKB-FUNC-128`
- **Spec (skb_datasheet.pdf p.1):** "Every beat accepted on the input appears exactly once on the output, in the order it was accepted."
- **requirement:** Every beat accepted on the input stream must appear exactly once on the output stream, in the order it was received.
- **fault_model:** A beat is incorrectly dropped or duplicated during the buffer's operation.
- **coverage_item:** cp_skb_beat_order and bins proving each beat appears only once
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n sequence driving this requirement
- **observation:** s_ready, m_valid, m_data, or m_last sampled at clock edges
- **check:** SVA assertion checking for beat duplication and missing
- **signoff:** cover bins hit and zero check failures
- **waiver:** (none)

## R03 - `TMR-RST-01`
- **Spec (tmr_datasheet.pdf p.1):** "All registers hold their reset values while rst_n is low."
- **requirement:** All registers hold their reset values while rst_n is low.
- **fault_model:** The registers do not retain their reset values when rst_n is low.
- **coverage_item:** cp_tmr_reset_value
- **stimulus:** rst_n = 0, all other signals are high and stable.
- **observation:** All registers show their reset values.
- **check:** scoreboard comparison: All registers' reset values match the expected reset values.
- **signoff:** cover bins hit for cp_tmr_reset_value with zero check failures.
- **waiver:** (none)

## R04 - `SKB-FUNC-130`
- **Spec (skb_datasheet.pdf p.1):** "The m_last flag of an output beat equals the s_last flag of the same input beat."
- **requirement:** The m_last flag of an output beat must equal the s_last flag of the same input beat.
- **fault_model:** A mismatch between the m_last and s_last flags in consecutive beats indicates a buffer overflow or underflow.
- **coverage_item:** cp_skb_m_last_s_last, bins proving multiple instances of m_last != s_last
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n sequence driving this requirement
- **observation:** m_ready sampled as high when the corresponding s_last is asserted.
- **check:** SVA assertion: `assert @(posedge clk) (m_ready == s_valid && m_last == s_last);
- **signoff:** cover bins hit and zero check failures, no violations of requirement found.
- **waiver:** (none)

## R05 - `TMR-REG-114`
- **Spec (tmr_datasheet.pdf p.1):** "Writes to read-only registers are ignored and answered with OKAY."
- **requirement:** Writes to read-only registers are ignored and answered with OKAY.
- **fault_model:** The TMR-Lite v1.0 IP block incorrectly handles write operations to read-only registers, ignoring the write requests instead of returning an error.
- **coverage_item:** cp_tmr_read_only_reg_write
- **stimulus:** AXI-Lite register writes to read-only registers (CTRL, LOAD, PRESCALE, STATUS) are ignored and answered with OKAY.
- **observation:** The TMR-Lite v1.0 IP block does not return an error when attempting to write to read-only registers.
- **check:** The scoreboard shows no errors related to the read-only register writes.
- **signoff:** All cover bins for read-only register writes have been hit, and there are no check failures.
- **waiver:** (none)

## R06 - `TMR-FUNC-108`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PERIODIC is 0, the counter stops at zero and STATUS.IDLE becomes 1."
- **requirement:** When CTRL.PERIODIC is 0, the counter stops at zero and STATUS.IDLE becomes 1.
- **fault_model:** Incorrect value for CTRL.PERIODIC; it should not affect the counter's state
- **coverage_item:** cp_counter_stop: one bin per instance where CTRL.PERIODIC=0
- **stimulus:** CTRL.PERIODIC=0, STATUS.IDLE=0, other inputs unchanged
- **observation:** AXI-Lite R channel rdata
- **check:** counter stop check: rdata[STATUS.IDLE] == 1 when CTRL.PERIODIC=0
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; one-shot stop-at-zero behaviour cannot be verified.

## R07 - `SKB-RST-01`
- **Spec (skb_datasheet.pdf p.1):** "The m_valid output must be low while reset is asserted."
- **requirement:** The m_valid output must be low while reset is asserted.
- **fault_model:** m_valid signal incorrectly asserts; reset not properly masked in the design
- **coverage_item:** cp_m_valid: one bin per instance of m_valid being high during reset
- **stimulus:** reset, then set m_valid to high for all instances where reset is asserted
- **observation:** AXI-Lite M channel m_valid
- **check:** m_valid check: m_valid == low when reset is asserted
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R08 - `TMR-FUNC-108`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PERIODIC is 0, the counter stops at zero and STATUS.IDLE becomes 1."
- **requirement:** When CTRL.PERIODIC is 0, the counter stops at zero and STATUS.IDLE becomes 1.
- **fault_model:** The counter continues to increment indefinitely when CTRL.PERIODIC is 0.
- **coverage_item:** cp_tmr_ctrl_periodic_0
- **stimulus:** Write CTRL.PERIODIC = 0 to the CTRL register.
- **observation:** STATUS.IDLE should be observed as 1 after writing CTRL.PERIODIC = 0.
- **check:** The counter value should not increment when STATUS.IDLE is 1.
- **signoff:** Cover bins hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; one-shot stop-at-zero behaviour cannot be verified.

## R09 - `SKB-FUNC-134`
- **Spec (skb_datasheet.pdf p.1):** "s_ready is low when two beats are stored."
- **requirement:** s_ready is low when two beats are stored.
- **fault_model:** incorrect s_ready value; two beats not detected as a single beat
- **coverage_item:** cp_s_ready: one bin per s_ready state transition
- **stimulus:** store two beats, then read s_ready
- **observation:** AXI-Lite R channel rdata
- **check:** s_ready check: rdata == expected value for single beat
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R10 - `SKB-FUNC-02`
- **Spec (skb_datasheet.pdf p.1):** "The output data and last flag must remain stable while m_valid is high and m_ready is low."
- **requirement:** The output data and last flag must remain stable while m_valid is high and m_ready is low.
- **fault_model:** m_valid changes to low, or m_ready changes to high.
- **coverage_item:** cp_stable_data: one bin per valid signal
- **stimulus:** Set m_valid to high and m_ready to low; observe output data and last flag.
- **observation:** AXI-Lite R channel rdata and rlast
- **check:** stable check: rdata == expected value, rlast == expected value
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R11 - `TMR-REG-120`
- **Spec (tmr_datasheet.pdf p.1):** "The byte strobes select which bytes of a register a write changes."
- **requirement:** The byte strobes in the TMR-Lite v1.0 IP block select which bytes of a register a write changes.
- **fault_model:** A byte strobe error would cause incorrect data to be written into the register.
- **coverage_item:** cp_tmr_byte_strobe
- **stimulus:** AXI-Lite writes to the TMR registers with specific byte strobes.
- **observation:** The write operation correctly selects and updates the specified bytes of the register.
- **check:** A scoreboard check verifies that all bytes are updated as expected.
- **signoff:** Cover bins for byte strobes hit, no SVA failures.
- **waiver:** (none)

## R12 - `TMR-REG-114`
- **Spec (tmr_datasheet.pdf p.1):** "Writes to read-only registers are ignored and answered with OKAY."
- **requirement:** Writes to read-only registers are ignored and answered with OKAY.
- **fault_model:** write to a read-only register triggers an error or does not trigger any response.
- **coverage_item:** cp_read_only_reg: one bin per read-only register
- **stimulus:** write to a read-only register, observe the response
- **observation:** AXI-Lite R channel rdata
- **check:** read_only_reg_check: rdata == expected value for read-only register
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R13 - `SKB-FUNC-02`
- **Spec (skb_datasheet.pdf p.1):** "The output data and last flag must remain stable while m_valid is high and m_ready is low."
- **requirement:** The output data and last flag must remain stable while m_valid is high and m_ready is low.
- **fault_model:** A change in the output data or last flag when m_valid is high and m_ready is low.
- **coverage_item:** cp_skb_data_stable, cp_skb_last_flag_stable
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready, m_valid, m_data, m_last
- **check:** SVA assertion checking for data and last flag stability
- **signoff:** cover bins hit and zero check failures
- **waiver:** (none)

## R14 - `TMR-FUNC-102`
- **Spec (tmr_datasheet.pdf p.1):** "The counter starts from LOAD.VALUE when CTRL.EN changes from 0 to 1."
- **requirement:** The counter starts from the value specified by CTRL.EN when it transitions from 0 to 1.
- **fault_model:** Counter does not start at the expected value upon EN changing from 0 to 1.
- **coverage_item:** cp_tmr_counter_start, bins [LOAD.VALUE, CTRL.EN=1]
- **stimulus:** Write LOAD.VALUE to CTRL.EN and observe counter starting from that value.
- **observation:** Counter starts from the specified value when EN changes from 0 to 1.
- **check:** Scoreboard comparison shows no discrepancy between expected and observed values.
- **signoff:** Cover bins [LOAD.VALUE, CTRL.EN=1] hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; counter loading cannot be verified on the register block alone.

## R15 - `TMR-ERR-117`
- **Spec (tmr_datasheet.pdf p.1):** "An access to an unmapped address is answered with SLVERR."
- **requirement:** An access to an unmapped address is answered with SLVERR.
- **fault_model:** unmapped address not mapped to a valid register or memory region
- **coverage_item:** cp_unmapped_access: one bin per unmap event
- **stimulus:** address that does not map to any valid register or memory region
- **observation:** AXI-Lite R channel rdata
- **check:** SLVERR check: rdata == SLVERR value from the error log
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R16 - `TMR-REG-111`
- **Spec (tmr_datasheet.pdf p.1):** "If hardware sets an IRQ_STAT bit in the same cycle as software clears it, the bit stays set."
- **requirement:** If hardware sets an IRQ_STAT bit in the same cycle as software clears it, the bit stays set.
- **fault_model:** IRQ_STAT bit not being reset when cleared by software
- **coverage_item:** cp_irq_stat_reset: one bin per cycle where IRQ_STAT is set and cleared
- **stimulus:** software clear IRQ_STAT followed by hardware set IRQ_STAT in the same cycle
- **observation:** AXI-Lite R channel rdata for IRQ_STAT bit
- **check:** irq_stat_check: rdata == reset value when IRQ_STAT is set and cleared
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R17 - `TMR-FUNC-106`
- **Spec (tmr_datasheet.pdf p.1):** "When the counter reaches zero, IRQ_STAT.EXPIRE is set."
- **requirement:** When the counter reaches zero, IRQ_STAT.EXPIRE is set.
- **fault_model:** Incorrect logic for setting IRQ_STAT.EXPIRE when counter reaches zero
- **coverage_item:** cp_counter_zero: one bin per counter value where it reaches zero
- **stimulus:** counter increment sequence until reaching zero
- **observation:** AXI-Lite R channel rdata
- **check:** counter check: rdata == expected counter value after increment
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; end-to-end expiry event generation at zero cannot be verified.

## R18 - `TMR-FUNC-102`
- **Spec (tmr_datasheet.pdf p.1):** "The counter starts from LOAD.VALUE when CTRL.EN changes from 0 to 1."
- **requirement:** The counter starts from LOAD.VALUE when CTRL.EN changes from 0 to 1.
- **fault_model:** Incorrect initial value; EN not toggled before starting the counter
- **coverage_item:** cp_counter_start: one bin per instance where CTRL.EN transitions from 0 to 1 and the counter is reset to LOAD.VALUE
- **stimulus:** CTRL.EN toggle, then load new value for LOAD.VALUE
- **observation:** AXI-Lite R channel rdata or register value after EN change
- **check:** counter start check: rdata == initial value from the register map
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; counter loading cannot be verified on the register block alone.

## R19 - `TMR-FUNC-107`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PERIODIC is 1, the counter reloads LOAD.VALUE after it reaches zero."
- **requirement:** CTRL.PERIODIC being 1 triggers the counter to reload LOAD.VALUE when it reaches zero.
- **fault_model:** Incorrect reload logic; CTRL.PERIODIC not triggering on a valid condition
- **coverage_item:** cp_counter_reload: one bin per reload event
- **stimulus:** CTRL.PERIODIC = 1, then decrement LOAD.VALUE until it reaches zero
- **observation:** AXI-Lite R channel rdata
- **check:** counter reload check: rdata == expected value after reload
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; periodic reload behaviour cannot be verified.

## R20 - `TMR-REG-111`
- **Spec (tmr_datasheet.pdf p.1):** "If hardware sets an IRQ_STAT bit in the same cycle as software clears it, the bit stays set."
- **requirement:** If hardware sets an IRQ_STAT bit in the same cycle as software clears it, the bit stays set.
- **fault_model:** The hardware incorrectly toggles the IRQ_STAT bit when both conditions are met.
- **coverage_item:** cp_tmr_irq_stat_cycle_match
- **stimulus:** Software writes to LOAD (VALUE) and hardware sets IRQ_STAT in the same cycle.
- **observation:** IRQ_STAT remains set after software clears it.
- **check:** The scoreboard shows that the bit is toggled incorrectly when both conditions are met.
- **signoff:** All cover bins hit, no check failures.
- **waiver:** (none)

## R21 - `TMR-TIM-104`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PRESCALE_EN is 1, the counter decrements once every PRESCALE.DIV + 1 clock cycles."
- **requirement:** CTRL.PRESCALE_EN must decrement the counter once every PRESCALE.DIV + 1 clock cycles.
- **fault_model:** Incorrect decrement rate; CTRL.PRESCALE_EN does not match the expected behavior.
- **coverage_item:** cp_counter_decrement: one bin per cycle of PRESCALE.DIV + 1
- **stimulus:** CTRL.PRESCALE_EN = 1, PRESCALE.DIV = n (where n is a positive integer)
- **observation:** AXI-Lite R channel rdata
- **check:** counter_decrement_check: rdata == expected value after decrement
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** Waived for TMR-Lite v1.0: DIV+1 rule is approved, but prescaled counter decrement cannot be verified without the counter core.

## R22 - `TMR-FUNC-107`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PERIODIC is 1, the counter reloads LOAD.VALUE after it reaches zero."
- **requirement:** When CTRL.PERIODIC is 1, the counter reloads LOAD.VALUE after it reaches zero.
- **fault_model:** The counter does not reload LOAD.VALUE when CTRL.PERIODIC is 1.
- **coverage_item:** cp_tmr_per_periodic
- **stimulus:** Write CTRL.PERIODIC to 1 and write LOAD.VALUE to a non-zero value.
- **observation:** Load VALUE should be reloaded after the counter reaches zero.
- **check:** The counter reloads LOAD.VALUE when CTRL.PERIODIC is 1.
- **signoff:** All bins of cp_tmr_per_periodic hit, and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; periodic reload behaviour cannot be verified.

## R23 - `SKB-FUNC-01`
- **Spec (skb_datasheet.pdf p.1):** "Once m_valid is asserted, it must remain asserted until an output handshake occurs."
- **requirement:** Once m_valid is asserted, it must remain asserted until an output handshake occurs.
- **fault_model:** m_valid remains asserted indefinitely without a valid and ready handshake.
- **coverage_item:** cp_skb_m_valid_stable
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n sequence driving this requirement
- **observation:** s_ready, m_valid, m_data sampled at clock edges
- **check:** SVA assertion checking for m_valid stability
- **signoff:** cover bins hit and zero check failures
- **waiver:** (none)

## R24 - `TMR-TIM-103`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PRESCALE_EN is 0, the counter decrements once per clock cycle."
- **requirement:** When CTRL.PRESCALE_EN is 0, the counter decrements once per clock cycle.
- **fault_model:** The counter should not decrement when PRESCALE_EN is 0.
- **coverage_item:** cp_tmr_ctrl_prescale_en
- **stimulus:** Write CTRL.PRESCALE_EN to 0 and observe the counter behavior.
- **observation:** Counter decrements once per clock cycle.
- **check:** Compare expected counter value with actual counter value on the scoreboard.
- **signoff:** Cover bins hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; counter decrement cannot be verified.

## R25 - `TMR-REG-110`
- **Spec (tmr_datasheet.pdf p.1):** "Writing 1 to an IRQ_STAT bit clears it; writing 0 to it has no effect."
- **requirement:** Writing 1 to the IRQ_STAT bit clears it, while writing 0 has no effect.
- **fault_model:** The hardware may not correctly clear the IRQ_STAT bit when written with 1.
- **coverage_item:** cp_tmr_irq_stat_clear
- **stimulus:** Write 1 to the IRQ_STAT bit and observe if it is cleared; write 0 to the IRQ_STAT bit and observe if it has no effect.
- **observation:** The IRQ_STAT bit was observed to be cleared when written with 1, but not affected by writing 0.
- **check:** A scoreboard check should show that the IRQ_STAT bit is correctly cleared when set to 1.
- **signoff:** Cover bins for cp_tmr_irq_stat_clear hit and no check failures.
- **waiver:** (none)

## R26 - `SKB-TIM-136`
- **Spec (skb_datasheet.pdf p.1):** "A beat accepted while the buffer is empty is presented on the output in the next clock cycle."
- **requirement:** A beat accepted while the buffer is empty is presented on the output in the next clock cycle.
- **fault_model:** Buffer overflow or underflow during stream processing.
- **coverage_item:** cp_skb_empty_buffer, bin_empty_buffer
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready, m_valid, m_data, m_last
- **check:** SVA assertion on buffer overflow/underflow detection
- **signoff:** cover bins hit and zero check failures
- **waiver:** (none)

## R27 - `TMR-TIM-103`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PRESCALE_EN is 0, the counter decrements once per clock cycle."
- **requirement:** CTRL.PRESCALE_EN must be 0 for the counter to decrement once per clock cycle.
- **fault_model:** Incorrect value of CTRL.PRESCALE_EN; it should not be 0.
- **coverage_item:** cp_counter_decrement: one bin per clock cycle
- **stimulus:** CTRL.PRESCALE_EN = 1, then read the counter's decrement count
- **observation:** AXI-Lite R channel rdata
- **check:** counter check: rdata == expected value for CTRL.PRESCALE_EN=0
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; counter decrement cannot be verified.

## R28 - `SKB-FUNC-130`
- **Spec (skb_datasheet.pdf p.1):** "The m_last flag of an output beat equals the s_last flag of the same input beat."
- **requirement:** The m_last flag of an output beat equals the s_last flag of the same input beat.
- **fault_model:** Incorrect value for m_last in output beat; s_last from input beat is not used or misused
- **coverage_item:** cp_m_last_eq_s_last: one bin per beat where m_last and s_last are compared
- **stimulus:** Set the m_last flag of an output beat to a specific value, then observe the behavior when comparing it with the s_last flag from the same input beat.
- **observation:** AXI-Lite R channel rdata or register value where the comparison is made
- **check:** m_last check: rdata == expected m_last value; s_last check: rdata == expected s_last value
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; mutants killed (kills M1, H3)
- **waiver:** (none)

## R29 - `SKB-FUNC-128`
- **Spec (skb_datasheet.pdf p.1):** "Every beat accepted on the input appears exactly once on the output, in the order it was accepted."
- **requirement:** Every beat accepted on the input appears exactly once on the output, in the order it was accepted.
- **fault_model:** beat mismatch; incorrect ordering of beats
- **coverage_item:** cp_beat_order: one bin per beat order
- **stimulus:** input sequence with all possible beats
- **observation:** AXI-Lite A channel adata
- **check:** beat check: adata == expected value for the beat
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R30 - `TMR-REG-120`
- **Spec (tmr_datasheet.pdf p.1):** "The byte strobes select which bytes of a register a write changes."
- **requirement:** The byte strobes in a register select the specific bytes that a write operation modifies.
- **fault_model:** Incorrect byte strobe configuration; bytes not selected correctly during write operations.
- **coverage_item:** cp_byte_strobe_select: one bin per byte strobe
- **stimulus:** Set byte strobes to different values and observe register modifications.
- **observation:** AXI-Lite W channel wdata or register state changes based on the selected bytes.
- **check:** byte_strobe_check: wdata == expected value for modified bytes from the register map
- **signoff:** coverage item hit in every seed of the final run; check silent on clean design; mutants killed (kills M1, H3)
- **waiver:** (none)

## R31 - `SKB-FUNC-01`
- **Spec (skb_datasheet.pdf p.1):** "Once m_valid is asserted, it must remain asserted until an output handshake occurs."
- **requirement:** Once m_valid is asserted, it must remain asserted until an output handshake occurs.
- **fault_model:** m_valid being deasserted before the expected output handshake
- **coverage_item:** cp_m_valid: one bin per cycle where m_valid is asserted
- **stimulus:** trigger m_valid to be asserted and observe its behavior over time
- **observation:** AXI-Lite M channel m_data
- **check:** m_valid check: m_data == expected value when m_valid is asserted
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R32 - `TMR-REG-110`
- **Spec (tmr_datasheet.pdf p.1):** "Writing 1 to an IRQ_STAT bit clears it; writing 0 to it has no effect."
- **requirement:** Writing 1 to the IRQ_STAT bit clears it, while writing 0 has no effect.
- **fault_model:** incorrect reset value; IRQ_STAT bit not cleared when written with 1
- **coverage_item:** cp_irq_stat_write: one bin per write operation on IRQ_STAT
- **stimulus:** write 1 to IRQ_STAT, then read IRQ_STAT; write 0 to IRQ_STAT, then read IRQ_STAT
- **observation:** AXI-Lite R channel rdata for IRQ_STAT
- **check:** reset check: rdata == reset value from the register map
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R33 - `SKB-FUNC-139`
- **Spec (skb_datasheet.pdf p.1):** "s_ready is high when fewer than two beats are stored."
- **requirement:** s_ready should be high only when fewer than two beats are stored.
- **fault_model:** The s_ready signal is incorrectly asserted when more than one beat is present in the buffer.
- **coverage_item:** cp_skb_store_count
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready, m_valid, m_data, m_last
- **check:** SVA assertion `assert (m_ready && s_valid && !s_last) assert (m_ready && s_valid && !s_last);'
- **signoff:** cover bins hit and zero check failures
- **waiver:** (none)

## R34 - `TMR-TIM-104`
- **Spec (tmr_datasheet.pdf p.1):** "When CTRL.PRESCALE_EN is 1, the counter decrements once every PRESCALE.DIV + 1 clock cycles."
- **requirement:** When CTRL.PRESCALE_EN is 1, the counter decrements once every PRESCALE.DIV + 1 clock cycles.
- **fault_model:** Counter underflows when PRESCALE_EN is 1 and PRESCALE.DIV + 1 clock cycles are not met.
- **coverage_item:** cp_tmr_pre_scale_en_div
- **stimulus:** Write CTRL.PRESCALE_EN to 1, write PRESCALE.DIV to the appropriate value.
- **observation:** Counter decrements once every PRESCALE.DIV + 1 clock cycles as expected.
- **check:** Scoreboard comparison: Counter status matches expected behavior.
- **signoff:** Cover bins hit and no check failures.
- **waiver:** Waived for TMR-Lite v1.0: DIV+1 rule is approved, but prescaled counter decrement cannot be verified without the counter core.

## R35 - `SKB-FUNC-134`
- **Spec (skb_datasheet.pdf p.1):** "s_ready is low when two beats are stored."
- **requirement:** s_ready should be low when two beats are stored.
- **fault_model:** The s_ready signal remains high even after two beats have been successfully written to the buffer.
- **coverage_item:** cp_skb_store_two_beats
- **stimulus:** s_valid/s_data/s_last, m_ready backpressure, rst_n
- **observation:** m_ready
- **check:** SVA assertion: `if (m_ready && s_valid && s_last) assert !m_ready;
- **signoff:** cover bins hit and zero check failures.
- **waiver:** (none)

## R36 - `TMR-FUNC-109`
- **Spec (tmr_datasheet.pdf p.1):** "The irq output is high whenever an IRQ_STAT bit and the matching IRQ_EN bit are both 1."
- **requirement:** The interrupt signal (IRQ) is asserted when both the Interrupt Status (IRQ_STAT) bit and the corresponding Enable (IRQ_EN) bit are set to 1.
- **fault_model:** A hardware bug where the IRQ output does not correctly reflect the state of both the IRQ_STAT and IRQ_EN bits.
- **coverage_item:** cp_tmr_irq_stat, cp_tmr_irq_en
- **stimulus:** Write the value 1 to the IRQ_STAT bit and the corresponding IRQ_EN bit in the registers.
- **observation:** The interrupt signal (IRQ) should be high.
- **check:** A scoreboard check that verifies the state of both bits before asserting the interrupt signal.
- **signoff:** Cover bins for cp_tmr_irq_stat and cp_tmr_irq_en hit, with no check failures.
- **waiver:** (none)

## R37 - `TMR-FUNC-109`
- **Spec (tmr_datasheet.pdf p.1):** "The irq output is high whenever an IRQ_STAT bit and the matching IRQ_EN bit are both 1."
- **requirement:** The interrupt output is high when both an IRQ_STAT bit and its corresponding IRQ_EN bit are set to 1.
- **fault_model:** Incorrect logic for generating the interrupt signal; bits not properly connected or inverted
- **coverage_item:** cp_irq_stat: one bin per bit in IRQ_STAT, cp_irq_en: one bin per bit in IRQ_EN
- **stimulus:** Set both IRQ_STAT and IRQ_EN to 1, then observe the interrupt output.
- **observation:** AXI-Lite R channel rdata
- **check:** irq_check: rdata == 1 when both bits are set; rdata == 0 otherwise
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R38 - `SKB-TIM-136`
- **Spec (skb_datasheet.pdf p.1):** "A beat accepted while the buffer is empty is presented on the output in the next clock cycle."
- **requirement:** A beat accepted while the buffer is empty is presented on the output in the next clock cycle.
- **fault_model:** beat acceptance when buffer is empty; incorrect timing handling
- **coverage_item:** cp_buffer_empty: one bin per beat acceptance
- **stimulus:** clock, reset, then accept a beat from an empty buffer
- **observation:** AXI-Lite R channel rdata
- **check:** buffer_empty_check: rdata == expected value when buffer is empty
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R39 - `TMR-ERR-117`
- **Spec (tmr_datasheet.pdf p.1):** "An access to an unmapped address is answered with SLVERR."
- **requirement:** An AXI-Lite write to an unmapped address results in a SLVERR.
- **fault_model:** A write to an unmapped address triggers the slave interface's error response.
- **coverage_item:** cp_tmr_unmapped_addr
- **stimulus:** AXI-Lite register writes to unmapped addresses.
- **observation:** SLVERR signal on the AXI-Lite slave interface.
- **check:** Scoreboard comparison showing SLVERR is triggered when an unmapped address is accessed.
- **signoff:** Cover bins for unmapped addresses hit, and no check failures.
- **waiver:** (none)

## R40 - `TMR-FUNC-106`
- **Spec (tmr_datasheet.pdf p.1):** "When the counter reaches zero, IRQ_STAT.EXPIRE is set."
- **requirement:** When the counter reaches zero, IRQ_STAT.EXPIRE is set.
- **fault_model:** Counter overflow (wraps around to zero)
- **coverage_item:** cp_tmr_counter_wrap
- **stimulus:** Write CTRL.EN = 1 and LOAD.VALUE = 0x00000000
- **observation:** IRQ_STAT.EXPIRE is set
- **check:** Check if IRQ_STAT.EXPIRE matches expected value (0 or 1)
- **signoff:** Cover bins hit: cp_tmr_counter_wrap[0], cp_tmr_counter_wrap[1]; No check failures.
- **waiver:** Waived for TMR-Lite v1.0: counter core is not delivered in RTL; end-to-end expiry event generation at zero cannot be verified.

## R41 - `TMR-RST-01`
- **Spec (tmr_datasheet.pdf p.1):** "All registers hold their reset values while rst_n is low."
- **requirement:** All registers hold their reset values while rst_n is low.
- **fault_model:** Incorrect reset signal; rst_n not low when required.
- **coverage_item:** cp_reset_hold: one bin per register holding its reset value
- **stimulus:** rst_n = 0, then read all registers in address order
- **observation:** AXI-Lite R channel rdata
- **check:** reset check: rdata == expected reset value from the register map
- **signoff:** coverage item hit in every seed of the final run; check silent on the clean design; listed mutants killed (kills M1, H3)
- **waiver:** (none)

## R42 - `SKB-FUNC-139`
- **Spec (skb_datasheet.pdf p.1):** "s_ready is high when fewer than two beats are stored."
- **requirement:** s_ready should be high when fewer than two beats are stored.
- **fault_model:** incorrect s_ready value; more than two beats stored
- **coverage_item:** cp_s_ready: one bin per beat count
- **stimulus:** store exactly two beats, then check s_ready state
- **observation:** AXI-Lite S channel s_ready
- **check:** s_ready check: s_ready == expected value based on number of stored beats
- **signoff:** coverage item hit in every seed; check silent on the clean design; mutants killed (kills M1, H3)
- **waiver:** (none)
