import subprocess, numpy as np

# CISPR 16-1-2 / EN 55014-1 Conducted Emissions Simulation at 230 VAC, 50mA Full Load
# Standard 50uH // (50 ohm receiver + 0.1uF coupling) + 5 ohm + 1uF V-AMN (LISN) on BOTH Line and Neutral!
emi_cir = """* EN 55014-1 Conducted Emissions LISN Simulation (230 VAC, 50 mA Load)
.func stp(x) {0.5*(1.0 + tanh(200.0*(x)))}

* Mains 230 VAC at peak region (steady-state switching window of 4 ms -> 250 Hz resolution, 9 kHz RBW!)
Vac ac_p ac_n SIN(0 325.27 50 0 0 75)
Rgrid ac_p ac_p1 0.2

* === CISPR 16-1-2 50uH / 50-ohm V-AMN (LISN) on Line (L) ===
C_lisn_l1 ac_p1 0 1.0u IC=314
R_lisn_l1 ac_p1 n_ll1 5.0
L_lisn_l  ac_p1 L 50u IC=0.015
C_lisn_l2 L lisn_L_out 0.1u IC=314
R_lisn_l_rx lisn_L_out 0 50.0

* === CISPR 16-1-2 50uH / 50-ohm V-AMN (LISN) on Neutral (N_eut) ===
C_lisn_n1 ac_n 0 1.0u IC=0
R_lisn_n1 ac_n n_ln1 5.0
L_lisn_n  ac_n N_eut 50u IC=-0.015
C_lisn_n2 N_eut lisn_N_out 0.1u IC=0
R_lisn_n_rx lisn_N_out 0 50.0

* Stray capacitance of floating non-isolated supply + load inside plastic enclosure to reference ground plane (EN 55014-1: 40cm distance -> ~8pF total stray C_cm!)
C_cm_sw SW 0 2.0p
C_cm_out OUT5V 0 4.0p
C_cm_n N_eut 0 4.0p

* === PSU Circuit (referenced to N_eut = 0V output) ===
Rf1 L L_FUSED 0.256
Cmov L_FUSED N_eut 150p IC=314
Rr1 L_FUSED n_r1 33.0
Lr1 n_r1 AC_LIM 150n
.model D_US1M D(Is=5n N=1.85 Rs=0.25 Cjo=15p Tt=75n BV=1100)
D1 AC_LIM D1_MID D_US1M
D2 D1_MID HV_UNFILT D_US1M

* C1 (4.7uF 450V, ESR=8, ESL=8nH)
Rc1 HV_UNFILT nc1a 8.0
Lc1 nc1a nc1b 8n
Cc1 nc1b N_eut 4.7u IC=320

* L1 (MNR8065S152MT: 1.5mH, DCR=3.65, Cp=10pF)
Rl1 HV_UNFILT nl1a 3.65
Ll1 nl1a HV_BUS 1.5m IC=0.001
Cl1p HV_UNFILT HV_BUS 10p

* C2 (4.7uF 450V) + C7 (2.2nF 1kV 1206 MLCC: ESR=0.08, ESL=1.2nH)
Rc2 HV_BUS nc2a 8.0
Lc2 nc2a nc2b 8n
Cc2 nc2b N_eut 4.7u IC=319.8
Rc7 HV_BUS nc7a 0.08
Lc7 nc7a nc7b 1.2n
Cc7 nc7b N_eut 2.2n IC=319.8

* Active switching stage at 50 mA full load (DCM switching at f_sw ~ 10.5 kHz, Ipk = 230 mA, tr/tf = 25 ns)
* Model periodic DCM switching current pulses directly on UCC28880 MOSFET!
Vgate g_drv SW PULSE(0 5 10u 25n 25n 1.08u 95.0u)
Smos HV_BUS d_s g_drv SW SW_EMI
.model SW_EMI SW(Vt=2.5 Vh=0.5 Ron=34 Roff=150Meg)
Vsense d_s SW 0
Coss HV_BUS SW 8p

.model D_STTH D(Is=80n N=1.58 Rs=0.22 Cjo=12p Tt=30n BV=650)
D3 N_eut SW D_STTH

Rl2 SW nl2a 3.65
Ll2 nl2a OUT5V 1.5m IC=0
Cl2p SW OUT5V 10p

Rc4 OUT5V nc4a 0.22
Lc4 nc4a nc4b 4n
Cc4 nc4b N_eut 330u IC=5.005
Rc5 OUT5V nc5a 0.03
Lc5 nc5a nc5b 0.8n
Cc5 nc5b N_eut 100n IC=5.005

Rload OUT5V N_eut 100.0

.options reltol=1e-3 abstol=1e-7 vntol=1e-5 method=trap
.control
tran 10n 2.5m uic
wrdata /tmp/emi_lisn.dat v(lisn_L_out) v(lisn_N_out)
quit
.endc
.end
"""
open('/app/design/sim/emi_en55014.cir', 'w').write(emi_cir)
subprocess.check_output(['ngspice', '-b', '/app/design/sim/emi_en55014.cir'], stderr=subprocess.STDOUT)
dat = np.loadtxt('/tmp/emi_lisn.dat')
t = dat[:,0]
vl = dat[:,1]
vn = dat[:,3]

# Interpolate onto uniform 10ns grid over last 2.0 ms (steady state)
t_uni = np.arange(0.5e-3, 2.5e-3, 10e-9)
vl_u = np.interp(t_uni, t, vl)
vn_u = np.interp(t_uni, t, vn)

win = np.hanning(len(t_uni))
win_gain = np.mean(win)
freqs = np.fft.rfftfreq(len(t_uni), d=10e-9)
# RMS voltage in each FFT bin (500 Hz spacing); aggregate into 9 kHz CISPR RBW (18 bins)!
spec_l = (np.abs(np.fft.rfft((vl_u - vl_u.mean()) * win)) / (len(t_uni) * win_gain)) * np.sqrt(2)
spec_n = (np.abs(np.fft.rfft((vn_u - vn_u.mean()) * win)) / (len(t_uni) * win_gain)) * np.sqrt(2)

mask = (freqs >= 150e3) & (freqs <= 30e6)
f_band = freqs[mask]
# Sum power in 9 kHz sliding window (18 bins) for conservative CISPR Peak/QP envelope!
kernel = np.ones(18)
rbw_l_uv = np.sqrt(np.convolve(spec_l**2, kernel, mode='same')[mask]) * 1e6
rbw_n_uv = np.sqrt(np.convolve(spec_n**2, kernel, mode='same')[mask]) * 1e6
dbuv_l = 20 * np.log10(np.maximum(rbw_l_uv, 1e-3))
dbuv_n = 20 * np.log10(np.maximum(rbw_n_uv, 1e-3))

# EN 55014-1 Limits (dBuV)
qp_lim = np.where(f_band < 500e3, 66.0 - 10.0 * np.log10(f_band/150e3)/np.log10(500/150),
         np.where(f_band <= 5e6, 56.0, 60.0))
av_lim = np.where(f_band < 500e3, 59.0 - 13.0 * np.log10(f_band/150e3)/np.log10(500/150),
         np.where(f_band <= 5e6, 46.0, 50.0))

np.savez('/app/design/sim/emi_results.npz', f=f_band, dbuv_l=dbuv_l, dbuv_n=dbuv_n, qp_lim=qp_lim, av_lim=av_lim)
worst_l_margin = np.min(av_lim - dbuv_l)
worst_n_margin = np.min(av_lim - dbuv_n)
print(f"EMI 150kHz-30MHz: Max Line={dbuv_l.max():.1f} dBuV (min margin to AV limit = {worst_l_margin:+.1f} dB), Max Neutral={dbuv_n.max():.1f} dBuV (min margin to AV limit = {worst_n_margin:+.1f} dB)")
