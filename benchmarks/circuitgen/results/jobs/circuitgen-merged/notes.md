- **One run per combination**, so small gaps mean little. Run again, a model could swap places with its neighbours.
- **Astra had a clearer brief.** Its first two boards were for the wrong 50-way connector, because the brief didn't say that the
  70754 interface unit is fitted. The brief was corrected and only Astra was run again. Opus and Gemini had worked it out themselves.
- **The two boards marked † were made under different conditions**, for an
  [earlier benchmark](https://github.com/cHemingway/llm_circuitgen_tests), so compare their time and cost loosely. They were scored
  the same way as the rest.
- **GPT-6.2 Sol was added** on 31 December 2026: one run at high effort with a free choice of tools, 26 minutes, $4.19 at API prices. It had
  the corrected brief that Astra had, and was scored once with the rules as they are now.
- **Most of Sol's parts cost is its 50-way connector**, $335.26 at list price from the last few of a discontinued part. Without the
  connector its parts come to $15.60.
- **The layout rules were set after seeing the first six boards.** A person settled the doubtful cases, then all six were reviewed
  again with the new rules. The reviewer is itself a Claude model.
- **Four guide items were marked again by a script on 28 December 2026:** decoupling placement, crystal circuit, crystal layout and
  USB resistors. The script measures the design files, in place of the reviewer's answers. Only crystal layout changed. Both Opus 5.6
  boards and both Astra boards went from partial to no, which took 1.6 to 1.9 points off their guide review. Their crystals are 6.9 to
  9.8 mm from the chip, and their two tracks differ by 2.3 to 3.5 mm. A partial allows only one miss out of the limits, which include
  5 mm of distance and 1 mm of difference.

<details>
<summary>Smaller points</summary>

- Gemini's trials are also a rerun, with the original brief. A fault in this benchmark's OpenRouter adapter stopped its first
  attempts within a minute, before any design work.
- The six trials run here come from three jobs on the same day, and the start time shown is that of the first.
- A separate 1.1 V regulator (both Astra boards) counts as a valid choice, because the RP2350 datasheet allows it.
- A person asked for some fixes to the outputs of the Opus 5.5 board. Its score and cost are both for the original design, not the
  version improved later after review comments.

</details>
