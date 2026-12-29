import subprocess, math, json
import numpy as np

# Complete SPICE subcircuit of UCC28880DR High-Side On/Off Current-Limited Switcher + Full PSU
# Models:
# - HVIN current source -> 5.0V VDD regulator (INL = 58uA when FB>1.02V, IFL = 72uA when switching)
# - Self-clocked hysteretic/on-off gate driver (f_sw_max = 62kHz, tON_MAX = 8.1us, tOFF_MIN = 8.1us)
# - Peak current limit comparator (ILIMIT = 235mA with di/dt slope delay, RDS(on) = 32 ohm, Coss = 8pF)
# - ATL431 precision 2.500V shunt regulator + EL357N optocoupler (CTR = 180%, pole at 45kHz)

spice_template = """* Non-Isolated 230VAC to 5V 50mA PSU - Corner Simulation ({TITLE})
.func stp(x) {{0.5*(1.0 + tanh(200.0*(x)))}}
.param VAC_RMS = {VAC}
.param VPK = {VPK}
.param RLOAD = {RLOAD_VAL}

* Mains AC source (50 Hz, starting at peak phase 90 deg for worst-case inrush & immediate startup)
Vac L_src 0 SIN(0 {{VPK}} 50 0 0 90)
Rsrc L_src L 0.4

* Primary Fuse F1 (SST0630: 0.256 ohm)
Rf1 L L_FUSED 0.256

* MOV RV1 (JVRS7S431KRF: 150pF + leakage < 0.5uA at 253VAC)
Cmov L_FUSED 0 150p
Rmov_leak L_FUSED 0 600Meg

* Flameproof Wirewound Surge/Inrush Resistor R1 (SMW333RJT: 33 ohm)
Rr1 L_FUSED AC_LIM 33.0

* Series Half-Wave Rectifiers D1, D2 (2x US1M)
.model D_US1M D(Is=5n N=1.85 Rs=0.25 Cjo=15p Tt=75n BV=1100 IBV=1u)
D1 AC_LIM D1_MID D_US1M
D2 D1_MID HV_UNFILT D_US1M

* HV Pi-Filter: C1 (4.7uF 450V) - L1 (1.5mH, 3.65R) - C2 (4.7uF 450V) + C7 (2.2nF 1kV)
Rc1 HV_UNFILT n_c1 12.0
Cc1 n_c1 0 {C_BULK}u {IC_HV}
Rl11 HV_UNFILT 0 120Meg
Rl1 HV_UNFILT n_l1 3.65
Ll1 n_l1 HV_BUS 1.5m
Cl1p HV_UNFILT HV_BUS 10p
Rc2 HV_BUS n_c2 12.0
Cc2 n_c2 0 {C_BULK}u {IC_HV}
Rl12 HV_BUS 0 120Meg
Cc7 HV_BUS 0 2.2n {IC_HV}

* === UCC28880DR Behavioral Switcher Model (Referenced to SW = Pins 1,2 GND) ===
* Internal HV regulator from HV_BUS (Pins 5,8) to VDD_SW (Pin 4 = SW + 5.0V), INL=58uA + DRAIN_ILEAK=3uA
Bhvin HV_BUS SW I = (61u + 14u * stp(1.02 - (v(FB_SW)-v(SW)))) * stp((v(HV_BUS)-v(SW)) - 25.0)
Vvdd VDD_SW SW 5.0
Cvdd VDD_SW SW 100n

* 62 kHz gated oscillator (T = 16.13us: 8.06us high, 8.07us low)
Vosc osc_clk 0 PULSE(0 5 10u 50n 50n 8.01u 16.13u)

* Current-sense & PWM latch approximation:
* In DCM with L2=1.5mH, each enabled clock cycle ramps MOSFET current from 0 to ILIM (~235mA) in t_on = L2 * ILIM / (V(HV_BUS)-V(OUT5V))
* Let's switch the actual 700V MOSFET cycle-by-cycle using an SR-style behavioral gate!
* R-S latch using capacitor state node 'q_latch': set on rising edge of osc_clk when V(FB_SW,SW) < 1.02V, reset when I(Vsense) > 0.235A or osc_clk == 0!
Bq 0 q_lat I = 4m * stp(v(osc_clk)-4.0) * stp(1.02 - (v(FB_SW)-v(SW))) * stp(1.5 - v(osc_dly)) * stp((v(HV_BUS)-v(SW))-30.0) - 12m * (stp(i(Vsense) - {ILIM_PK}) + stp(1.0 - v(osc_clk)))
Cq q_lat 0 10p IC=0
Rq q_lat 0 100k
Dql 0 q_lat DCLMP
Dqh q_lat v5_ref DCLMP
V5r v5_ref 0 5.0
.model DCLMP D(Is=1p N=0.2)
* Small RC delay on osc_clk so set pulse is 350ns wide (rising-edge triggered!)
Rosc osc_clk osc_dly 1k
Cosc osc_dly 0 350p IC=0

* High-side 700V MOSFET (RDSon = 34 ohm, Coss = 8pF) between HV_BUS and SW
Smos HV_BUS d_sense q_lat 0 SW_MOS
.model SW_MOS SW(Vt=2.5 Vh=0.4 Ron=34 Roff=150Meg)
Vsense d_sense SW 0
Coss HV_BUS SW 8p

* Freewheeling Diode D3 (STTH1L06U: VF~0.68V@0.15A, Cjo=12pF, trr=35ns) from 0 (N) to SW
.model D_STTH D(Is=80n N=1.58 Rs=0.22 Cjo=12p Vj=0.6 M=0.35 Tt=30n BV=650 IBV=1u)
D3 0 SW D_STTH

* Buck Power Inductor L2 (MNR8065S152MT: 1.5mH, DCR=3.65 ohm, Cp=10pF)
Rl2 SW n_l2 3.65
Ll2 n_l2 OUT5V {L2_VAL}m
Cl2p SW OUT5V 10p

* Output Capacitors C4 (VZH331M1ATR-0607: 330uF, ESR=0.22 ohm) + C5 (100nF MLCC)
Rc4 OUT5V n_c4 0.22
Cc4 n_c4 0 {COUT_VAL}u {IC_OUT}
Cc5 OUT5V 0 100n {IC_OUT}

* Output OVP TVS D4 (SMBJ6.0A: breakdown ~6.8V)
.model D_TVS6 D(Is=1p N=1.5 BV=6.8 IBV=1m)
D4 0 OUT5V D_TVS6

* Precision Feedback: R4=100k, R5=100k, U3=ATL431 (2.500V), R3=1k, R6=27k, C6=10nF, U2=EL357N, R2=100k
R4 OUT5V FB_REF {R4_VAL}k
R5 FB_REF 0 {R5_VAL}k
R3 OUT5V LED_A 1k
R6 LED_A K_431 27k
.model D_LED D(Is=1e-16 N=1.55 Rs=2 Cjo=15p)
Dled LED_A K_431 D_LED
* ATL431 behavioral model (Vref=2.500V, gain=1000, clamped >= 1.8V to OUT5V, Iq=20uA)
C6 K_431 FB_REF 10n
Batl K_431 0 I = (20u + uramp(v(FB_REF) - {VREF_VAL}) * 0.25) * stp(v(K_431) - 1.90)
Datl_min 0 K_431 D_US1M

* Optocoupler phototransistor (CTR = 180%, bandwidth pole ~ 50kHz) from VDD_SW to FB_SW, R2=100k to SW
Bopto VDD_SW FB_SW I = min(1.8 * i(Dled), (v(VDD_SW)-v(FB_SW))/150.0)
R2 FB_SW SW 100k
Copto FB_SW SW 25p

* External Load
Rload OUT5V 0 {{RLOAD}}

.options reltol=1e-3 abstol=1e-7 vntol=1e-4 method=trap maxord=2
.control
tran {TSTEP} {TSTOP} uic
wrdata {DATFILE} v(L) v(L_FUSED) v(AC_LIM) v(D1_MID) v(HV_UNFILT) v(HV_BUS) v(SW) v(VDD_SW) v(FB_SW) v(OUT5V) v(FB_REF) v(LED_A) v(K_431) i(Vac) i(Vsense)
quit
.endc
.end
"""

# 1. Cold Startup Test at 207 VAC, 50mA load (Rload = 100 ohm), min C_bulk (-20% = 3.76uF)
cir1 = spice_template.format(
    TITLE="Cold Startup 207VAC 50mA", VAC=207.0, VPK=207.0*1.41421356, RLOAD_VAL=100.0,
    C_BULK=3.76, IC_HV="IC=0", ILIM_PK=0.235, L2_VAL=1.5, COUT_VAL=330.0, IC_OUT="IC=0",
    R4_VAL=100.0, R5_VAL=100.0, VREF_VAL=2.500, TSTEP="0.5u", TSTOP="45m", DATFILE="/tmp/sim_startup_207.dat"
)
open('/app/design/sim/startup_207.cir', 'w').write(cir1)
subprocess.check_output(['ngspice', '-b', '/app/design/sim/startup_207.cir'], stderr=subprocess.STDOUT)
d1 = np.loadtxt('/tmp/sim_startup_207.dat')
t1 = d1[:,0]
vhv1 = d1[:,11]   # v(HV_BUS) is 6th var -> col 2*5+1 = 11
vout1 = d1[:,19]  # v(OUT5V) is 10th var -> col 2*9+1 = 19
ss = t1 >= 0.025  # last 20ms (one full 50Hz mains cycle in steady state!)
t_reach_4v5 = t1[np.where(vout1 >= 4.5)[0][0]] * 1e3
print(f"STARTUP 207VAC 50mA: reaches 4.5V in {t_reach_4v5:.2f} ms | Steady-state (25-45ms): V_HV_BUS min={vhv1[ss].min():.1f}V, max={vhv1[ss].max():.1f}V | Vout avg={vout1[ss].mean():.4f}V, min={vout1[ss].min():.4f}V, max={vout1[ss].max():.4f}V, ripple={(vout1[ss].max()-vout1[ss].min())*1e3:.1f}mVpp")

# 2. Steady-state at 253 VAC, 50mA & 0mA (for voltages.csv and ripple check!)
for load_name, rload, ic_out in [("253VAC_50mA", 100.0, "IC=5.0"), ("253VAC_0mA", 100e6, "IC=5.0")]:
    cir = spice_template.format(
        TITLE=load_name, VAC=253.0, VPK=253.0*1.41421356, RLOAD_VAL=rload,
        C_BULK=4.7, IC_HV="IC=355", ILIM_PK=0.250, L2_VAL=1.5, COUT_VAL=264.0, IC_OUT=ic_out,
        R4_VAL=100.0, R5_VAL=100.0, VREF_VAL=2.500, TSTEP="0.5u", TSTOP="42m", DATFILE=f"/tmp/sim_{load_name}.dat"
    )
    open(f'/app/design/sim/{load_name}.cir', 'w').write(cir)
    subprocess.check_output(['ngspice', '-b', f'/app/design/sim/{load_name}.cir'], stderr=subprocess.STDOUT)
    d = np.loadtxt(f'/tmp/sim_{load_name}.dat')
    t = d[:,0]
    m = t >= 0.022 # full 20ms cycle 22ms..42ms
    vout = d[m, 19]
    print(f"{load_name}: Vout avg={vout.mean():.4f}V, min={vout.min():.4f}V, max={vout.max():.4f}V, ripple={(vout.max()-vout.min())*1e3:.1f}mVpp")
    if load_name == "253VAC_50mA":
        names = ['L','L_FUSED','AC_LIM','D1_MID','HV_UNFILT','HV_BUS','SW','VDD_SW','FB_SW','+5V','FB_REF','LED_A','K_431']
        for idx, nm in enumerate(names):
            vv = d[m, 2*idx+1]
            print(f"  NET {nm:10s}: min={vv.min():+8.2f}V, max={vv.max():+8.2f}V")
