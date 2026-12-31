# Pinout sources for `known_parts.py`

Checked on 2026-12-27 by Claude against text extracted from each source, without viewing the package drawings.
Every pin number and output voltage in the tables that `electrical_checks.py` uses matched for the parts below, which include every chip it follows on the
eight saved boards.

| Part | Source |
|---|---|
| TPIC6B595 | [msarnoff ChipDB](https://www.msarnoff.org/chipdb/TPIC6B595) and [pinoutdb](https://pinoutdb.org/en/component/tpic6b595). TI's text puts SRCK on pin 15 as well as DRAIN5; both of these, and the LCSC symbol on a saved board, give 13 |
| TPIC6C595 | TI datasheet |
| 74HCT165, 74HC595, 74HCT595 | Nexperia datasheets |
| SN74LV165A | [TI](https://www.ti.com/lit/gpn/sn74lv165a). It says that CLK and CLK INH are interchangeable, as the script assumes |
| SN74LV595A | [TI](https://www.ti.com/lit/gpn/SN74LV595A) |
| 74AHCT04, 74AHCT14 | Nexperia: [04](https://datasheetspdf.com/datasheet/74AHCT04.html) (inputs and outputs only), [14](https://www.mouser.com/datasheet/2/916/74AHC_AHCT14-2937141.pdf) |
| SN74LVC07A, SN74AHCT125 | TI datasheets |
| SN74LVC125A | [TI](https://ti.com/document-viewer/lit/html/SCAS290T/GUID-2601E30B-9020-4BE6-8C87-FD529514412D) |
| SN74LVC1G17 | [TI](https://www.ti.com/lit/gpn/sn74lvc1g17) |
| TLP2361 | Toshiba datasheet |
| TLP2362 | [Toshiba](https://toshiba.semicon-storage.com/info/docget.jsp?did=7706&prodName=TLP2362) |
| HCPL-0631, HCPL-2631 | HP datasheet |
| IB0505LS, IF0505S, F0512S | [Mornsun catalogue](https://diamondelec.co.uk/wp-content/uploads/2020/12/Mornsun-DC-DC-Converter-Catalogue.pdf), which lists the earlier R2 versions. The boards use R3 |
| B0505S, B0509S | [LCSC symbol for the B0505S](https://www.flux.ai/lcsc/b0505s-1wr3~em7k.md). The B0509S is the 9 V part in the same series |
| TMR 1-0511 | Traco datasheet |
| AP2112K, ME6211C, TLV733, TLV755, TPS22919 | Manufacturers' datasheets |
| AP2204K, SOT-23-5 | [Diodes](https://www.diodes.com/assets/Datasheets/AP2204.pdf), page 3. Added on 2026-12-31 for GPT-6.2 Sol's board |
| TPS22918, SOT-23-6 | [TI](https://www.ti.com/lit/ds/symlink/tps22918.pdf), page 3. Added on 2026-12-31 for GPT-6.2 Sol's board |
| LTP3311 | Linearin datasheet, as quoted in the log of the board that uses it |
| HT7533-1 | [Holtek](https://atta.szlcsc.com/upload/public/pdf/source/20250210/C9238B1D00F83046D6644632F130CE9C.pdf) |
| 78L05, SOT-89 | [LCSC-hosted datasheet](https://atta.szlcsc.com/upload/public/pdf/source/20220606/918152B3BEAEFAD093E77E422C3DE174.pdf), and the LCSC symbol on a saved board |
| L78M05 | [LCSC symbol](https://www.flux.ai/lcsc/l78m05acdt-tr~nfbl.md) |
| AO3400A, AO3401A | components101; [community symbol](https://www.flux.ai/jecstronic/ao3401a~9r5.md) |
| USBLC6-2SC6 | [Community symbol](https://www.flux.ai/vasy_skral/usblc6-2sc6~g1b.md), and the LCSC symbol on a saved board |
| RP2354A | Raspberry Pi's symbol for the RP2350A, which has the same QFN-60 pinout |
| USB type B socket | [USB 2.0 pinout](https://www.aggsoft.com/usb-pinout-cable/usb2.htm) |

- **Weakest sources:** the AO3400A, AO3401A, USBLC6-2SC6, L78M05 and B0505S rest on symbols or secondary pages, as their datasheets give
  the pins only in a drawing or weren't found.
- **Not checked:** other parts that the patterns also accept, such as a 74HC34 or a 1G04. No saved board uses one.
- **Isolator LED current:** the script flags less than 0.3 mA. Datasheet maximum thresholds are 1.6 mA for the TLP2361 and 5 mA for the
  TLP2362, so an LED run at 0.3 to 5 mA can be marginal and still pass. That is left to the reviews.

## Other figures the script relies on

| Figure | Source |
|---|---|
| 11 decoupling capacitors by the MCU, 3 pF of stray capacitance | Raspberry Pi's "Hardware design with RP2350", pages 9, 14 and 21 (in `guide/`) |
| The USB loader assumes a 12 MHz crystal | [RP2350 register description](https://docs.embassy.dev/rp-pac/git/rp235x/otp_data/regs/struct.BootselPllCfg.html). Another frequency has to be set in the chip's one-time memory first |
| ABM8-272-T3: 10 pF load | [Abracon](https://abracon.com/datasheets/ABM8-272-T3.pdf) |
| X322512MSB4SI: 20 pF load | [LCSC](https://www.lcsc.com/product-detail/C9002.html) |
| 74HC165 reads 3.15 V as high at 4.5 V, 4.2 V at 6 V (0.7 of the supply); 74HCT165 reads 2.0 V | [Nexperia](https://assets.nexperia.com/documents/data-sheet/74HC_HCT165.pdf) |
| The meter's high is 2.4 V to 6 V | Solartron manual, page 9.1 (in `guide/`) |

The limits of 4 capacitors and 3 times the crystal's load are our judgement, not datasheet figures.
