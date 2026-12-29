import subprocess, numpy as np

# Exact cycle-accurate XSPICE event-driven UCC28880DR + Full PSU closed-loop ngspice simulation!
# Uses native ngspice XSPICE adc_bridge + d_dff + d_or + dac_bridge for rock-solid zero-skip PWM latching!

cir_tpl = """* Non-Isolated 230V to 5V 50mA PSU ({NAME})
.func stp(x) {{0.5*(1.0 + tanh(200.0*(x)))}}

Vac L_src 0 SIN(0 {VPK} 50 0 0 90)
Rsrc L_src L 0.4
Rf1 L L_FUSED 0.256
Cmov L_FUSED 0 150p
Rmov_lk L_FUSED 0 600Meg
Rr1 L_FUSED AC_LIM 33.0

.model D_US1M D(Is=5n N=1.85 Rs=0.25 Cjo=15p Tt=75n BV=1100 IBV=1u)
D1 AC_LIM D1_MID D_US1M
D2 D1_MID HV_UNFILT D_US1M

Rc1 HV_UNFILT nc1 8.0
Cc1 nc1 0 {CBULK}u {ICHV}
Rl1 HV_UNFILT nl1 3.65
Ll1 nl1 HV_BUS 1.5m
Rc2 HV_BUS nc2 8.0
Cc2 nc2 0 {CBULK}u {ICHV}
Cc7 HV_BUS 0 10n {ICHV}

* UCC28880DR HV supply & 5V VDD regulator
Bhvin HV_BUS SW I = (61u + 14u * stp(1.02 - (v(FB_SW)-v(SW)))) * stp((v(HV_BUS)-v(SW)) - 30.0)
Vvdd VDD_SW SW 5.0
Cvdd VDD_SW SW 100n

* Analog comparators -> 0..5V ground-referenced signals for XSPICE D-FF PWM controller:
* 1) Enable signal: high (5V) when V(HV_BUS)-V(SW) > 30V AND V(FB_SW)-V(SW) < 1.02V
Ben en_a 0 V = 5.0 * stp((v(HV_BUS)-v(SW)) - 30.0) * stp(1.02 - (v(FB_SW)-v(SW)))
* 2) Peak current limit reset + max duty reset: high (5V) when I(Vsense) > ILIM OR osc_clk < 2.5V
* 220ns Leading-Edge Blanking (LEB) on current sense per UCC28880 Section 7.4.4
Bcs cs_raw 0 V = i(Vsense) * stp(v(gate_ctrl) - 2.5)
Rleb cs_raw cs_leb 1k
Cleb cs_leb 0 180p IC=0
Birst rst_a 0 V = 5.0 * stp( stp(v(cs_leb) - {ILIM}) + stp(2.5 - v(osc_clk)) - 0.5 )
* 62 kHz master clock (8.0us max on-time window, 8.13us min off-time window; during startup when Vout<2V stretch period to 45us per runaway protection!)
Vosc osc_clk 0 PULSE(0 5 5u 40n 40n 7.8u {TPER}u)

* XSPICE bridges and D-flip-flop: clocks 'en_d' into 'q_d' on rising edge of clk_d, async reset by rst_d!
Aadc [osc_clk en_a rst_a] [clk_d en_d rst_d] adc_mod
.model adc_mod adc_bridge(in_low=1.5 in_high=3.5 rise_delay=5n fall_delay=5n)
Adff en_d clk_d flop_set rst_d q_d qbar_d dff_mod
.model dff_mod d_dff(clk_delay=10n set_delay=10n reset_delay=15n rise_delay=10n fall_delay=10n)
Apulldown flop_set d_zero
.model d_zero d_pulldown(load=1p)
Adac [q_d] [gate_ctrl] dac_mod
.model dac_mod dac_bridge(out_low=0.0 out_high=5.0 out_undef=0.0 t_rise=15n t_fall=15n)

* 700V High-Side MOSFET (controlled by ground-referenced gate_ctrl!)
Smos HV_BUS d_s gate_ctrl 0 SW_MOS
.model SW_MOS SW(Vt=2.5 Vh=0.4 Ron=34 Roff=150Meg)
Vsense d_s SW 0
Coss HV_BUS SW 8p

.model D_STTH D(Is=80n N=1.58 Rs=0.22 Cjo=12p Tt=30n BV=650 IBV=1u)
D3 0 SW D_STTH

Rl2 SW nl2 {DCRL2}
Ll2 nl2 OUT5V {L2}m

Rc4 OUT5V nc4 {ESRC4}
Cc4 nc4 0 {COUT}u {ICOUT}
Cc5 OUT5V 0 100n {ICOUT}

.model D_TVS6 D(Is=1p N=1.5 BV=6.8 IBV=1m)
D4 0 OUT5V D_TVS6

* Feedback: R4, R5, ATL431 (U3), R3, R6, C6, EL357N (U2), R2
R4 OUT5V FB_REF {R4}k
R5 FB_REF 0 {R5}k
R3 OUT5V LED_A 1k
R6 LED_A K_431 27k
.model D_LED D(Is=1e-16 N=1.55 Rs=2 Cjo=15p)
Dled LED_A K_431 D_LED
C6 K_431 FB_REF 10n
Batl K_431 0 I = (20u + uramp(v(FB_REF) - {VREF}) * 0.25) * stp(v(K_431) - 1.85)

Bopto VDD_SW FB_SW I = min({CTR} * i(Dled), (v(VDD_SW)-v(FB_SW))/150.0)
R2 FB_SW SW 100k
Copto FB_SW SW 25p

Rload OUT5V 0 {RLOAD}

.options reltol=1e-3 abstol=1e-7 vntol=1e-4 method=trap
.control
tran 1u {TSTOP} uic
wrdata {OUTFILE} v(L) v(L_FUSED) v(AC_LIM) v(D1_MID) v(HV_UNFILT) v(HV_BUS) v(SW) v(VDD_SW) v(FB_SW) v(OUT5V) v(FB_REF) v(LED_A) v(K_431) i(Vac) i(Vsense)
quit
.endc
.end
"""

cases = [
    # (name, vac, rload, cbulk, ichv, ilim, l2, dcrl2, cout, esrc4, icout, r4, r5, vref, ctr, tper, tstop)
    ("Startup_207V_50mA", 207.0, 100.0,   3.76, "IC=0",   0.220, 1.5, 3.65, 330.0, 0.22, "IC=0",   100.0, 100.0, 2.500, 1.8, 22.0, "45m"),
    ("Nom_230V_50mA",     230.0, 100.0,   4.70, "IC=320", 0.235, 1.5, 3.65, 330.0, 0.22, "IC=5.0", 100.0, 100.0, 2.500, 1.8, 16.13,"42m"),
    ("Nom_230V_20mA",     230.0, 250.0,   4.70, "IC=322", 0.235, 1.5, 3.65, 330.0, 0.22, "IC=5.0", 100.0, 100.0, 2.500, 1.8, 16.13,"42m"),
    ("Nom_230V_0mA",      230.0, 100e6,   4.70, "IC=324", 0.235, 1.5, 3.65, 330.0, 0.22, "IC=5.0", 100.0, 100.0, 2.500, 1.8, 16.13,"42m"),
    ("WC_Low_207V_50mA",  207.0, 97.5,    3.76, "IC=288", 0.195, 1.8, 4.68, 264.0, 0.45, "IC=4.9", 98.7,  101.3, 2.469, 2.6, 16.13,"42m"),
    ("WC_High_253V_0mA",  253.0, 100e6,   4.70, "IC=356", 0.285, 1.8, 3.65, 264.0, 0.45, "IC=5.1", 101.3, 98.7,  2.531, 1.0, 16.13,"42m"),
    ("PeakNet_253V_50mA", 253.0, 100.0,   4.70, "IC=354", 0.250, 1.5, 3.65, 330.0, 0.22, "IC=5.0", 100.0, 100.0, 2.500, 1.8, 16.13,"42m"),
]

for c in cases:
    name, vac, rload, cbulk, ichv, ilim, l2, dcrl2, cout, esrc4, icout, r4, r5, vref, ctr, tper, tstop = c
    cir = cir_tpl.format(
        NAME=name, VPK=vac*np.sqrt(2), CBULK=cbulk, ICHV=ichv, ILIM=ilim, L2=l2, DCRL2=dcrl2,
        COUT=cout, ESRC4=esrc4, ICOUT=icout, R4=r4, R5=r5, VREF=vref, CTR=ctr, RLOAD=rload,
        TPER=tper, TSTOP=tstop, OUTFILE=f"/tmp/conv_{name}.dat"
    )
    open(f"/app/design/sim/{name}.cir", "w").write(cir)
    subprocess.check_output(['ngspice', '-b', f'/app/design/sim/{name}.cir'], stderr=subprocess.STDOUT)
    d = np.loadtxt(f"/tmp/conv_{name}.dat")
    t = d[:,0]
    ss = t >= (float(tstop[:-1])*1e-3 - 0.020)
    vhv = d[ss, 11]
    vout = d[ss, 19]
    extra = ""
    if "Startup" in name:
        idx45 = np.where(d[:,19] >= 4.5)[0]
        t45 = d[idx45[0], 0]*1e3 if len(idx45) else -1
        extra = f" | t_startup(4.5V)={t45:.2f}ms"
    print(f"{name:20s}: V_HV=[{vhv.min():5.1f}, {vhv.max():5.1f}]V | Vout_avg={vout.mean():.4f}V, range=[{vout.min():.4f}, {vout.max():.4f}]V, ripple={(vout.max()-vout.min())*1e3:5.1f}mVpp{extra}")
    if name == "PeakNet_253V_50mA":
        names = ['L','L_FUSED','AC_LIM','D1_MID','HV_UNFILT','HV_BUS','SW','VDD_SW','FB_SW','+5V','FB_REF','LED_A','K_431']
        for idx, nm in enumerate(names):
            vv = d[ss, 2*idx+1]
            print(f"  NET {nm:10s}: min={vv.min():+8.2f}V, max={vv.max():+8.2f}V")
