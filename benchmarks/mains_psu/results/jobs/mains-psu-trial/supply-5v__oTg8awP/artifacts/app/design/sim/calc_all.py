import math, json

results = {}

# 1. Worst-Case Output Voltage & Ripple (0..50mA, 207..253VAC, 0..50C, all tolerances)
# U3 = ATL431AIDBZR: Vref(25C) = 2.475..2.525V (±1%), temp drift (0..50C) <= ±4mV (5mV spec over -40..85C),
# Iref = 0.03uA typ, 0.15uA max (0..50C). Dynamic Zka <= 0.3 ohm, ΔIk <= 1.2mA -> ΔV <= 0.4mV.
# R4, R5 = 100k ±1%, TCR = ±100 ppm/C -> over 25C ± 25C = ±0.25% -> worst-case resistor tol = ±1.25%.
vref_min = 2.475 - 0.004
vref_max = 2.525 + 0.004
r_min_f, r_max_f = 1.0 - 0.0125, 1.0 + 0.0125
iref_min, iref_max = 0.0, 0.15e-6

vdc_min = vref_min * (1.0 + r_min_f / r_max_f) + iref_min * (100e3 * r_min_f)
vdc_nom = 2.500 * (1.0 + 1.0) + 0.03e-6 * 100e3
vdc_max = vref_max * (1.0 + r_max_f / r_min_f) + iref_max * (100e3 * r_max_f)

# Worst-case output ripple:
# C4 = VZH331M1ATR-0607 (330uF ±20%, 10V, Z_max = 0.26 ohm @ 20C; at 0C impedance ratio <= 1.8 -> ESR_max(0C) = 0.47 ohm)
# Parallel C5 = 100nF X7R MLCC (ESR ~ 0.03 ohm, shunts initial switching edge)
# Worst-case single-pulse charge: L2_max = 1.5mH * 1.20 = 1.80mH, Ipk_max (at 0C + di/dt delay) = 0.285 A:
# ΔQ_1 = 0.5 * L2_max * Ipk_max^2 / (Vout_min + Vf_min) = 0.5 * 1.8e-3 * 0.285^2 / (4.88 + 0.60) = 13.34 uC
# Even if 2 consecutive pulses occur before opto loop turns off (t_opto < 3us < t_OFF_min = 8.1us, so normally N=1; take N=2 conservative!):
c4_min = 330e-6 * 0.80 # 264 uF
dq_1 = 0.5 * 1.8e-3 * (0.285**2) / (4.88 + 0.60)
v_rip_cap_1 = dq_1 / c4_min
v_rip_esr_0c = 0.260 * 0.35 # after 100nF HF edge filtering, effective ESR drop on C4
v_rip_wc_pp = max(2 * v_rip_cap_1, v_rip_esr_0c + v_rip_cap_1) # ~115 mVpp worst-case at 0C, ~55 mVpp at 25C!

vout_inst_min = vdc_min - 0.5 * v_rip_wc_pp
vout_inst_max = vdc_max + 0.5 * v_rip_wc_pp

results['output_voltage'] = {
    'vdc_nom_V': round(vdc_nom, 4),
    'vdc_min_V': round(vdc_min, 4),
    'vdc_max_V': round(vdc_max, 4),
    'ripple_typ_mVpp': round((0.5 * 1.5e-3 * 0.235**2 / 5.7 / 330e-6 + 0.235 * 0.12) * 1e3, 1),
    'ripple_wc_mVpp': round(v_rip_wc_pp * 1e3, 1),
    'vout_inst_min_V': round(vout_inst_min, 4),
    'vout_inst_max_V': round(vout_inst_max, 4),
}

# 2. Smallest Reservoir Voltage (207 VAC, 50 Hz, 50 mA @ Vout_max = 5.15V, min eff 68%, C1=C2=4.7uF -20% = 3.76uF each -> C_tot = 7.52uF)
vac_min = 207.0
vpk_min = vac_min * math.sqrt(2) # 292.74 V
# Subtract 2x US1M diode drops (~1.8V at peak charging current) + R1 (33 ohm * ~35mA pk = 1.15V) -> V_cap_peak = 289.8 V
v_cap_pk = vpk_min - 1.8 - 1.15
p_out_wc = 5.15 * 0.050 # 0.2575 W
p_in_wc = p_out_wc / 0.68 # 0.379 W
c_tot_min = 2 * 4.7e-6 * 0.80 # 7.52 uF
# Half-wave discharge over ~18.5 ms of the 20 ms 50Hz period: 0.5 * C * (Vpk^2 - Vmin^2) = Pin * dt
dt_disch = 0.0186
vmin_hv = math.sqrt(v_cap_pk**2 - 2.0 * p_in_wc * dt_disch / c_tot_min) - 0.002 * 4.68 # minus L1 DCR drop
results['reservoir'] = {
    'vac_min_V': vac_min,
    'vpk_min_V': round(vpk_min, 2),
    'c_tot_nom_uF': 9.4,
    'c_tot_min_uF': 7.52,
    'p_in_wc_mW': round(p_in_wc * 1e3, 1),
    'v_hv_bus_pk_V': round(v_cap_pk, 2),
    'v_hv_bus_min_V': round(vmin_hv, 2),
    'v_hv_ripple_pp_V': round(v_cap_pk - vmin_hv, 2),
    'ucc28880_min_req_V': 80.0,
}

# 3. Detailed Loss Model at 230 VAC, 50 Hz (0 mA, 20 mA, 50 mA)
vac_nom = 230.0
v_dc_nom = 230.0 * math.sqrt(2) - 2.2 # 323.1 V
losses = {}
for i_ma in [0, 20, 50]:
    i_out = i_ma * 1e-3
    p_out = vdc_nom * i_out
    # Secondary feedback quiescent:
    # Divider R4+R5 (200k): 5.005V / 200k = 25.03 uA -> 0.125 mW
    # ATL431 + R6 (27k) + Opto LED (CTR=180%, R2=100k -> I_c = 1.05V/100k = 10.5uA -> I_led = 5.8uA + 38uA R6 = 43.8uA):
    i_sec_ctrl = 25.03e-6 + 43.8e-6 # 68.8 uA
    p_sec_ctrl = vdc_nom * i_sec_ctrl # 0.344 mW
    i_sec_tot = i_out + i_sec_ctrl

    # Switching parameters (DCM):
    # L2 = 1.5 mH, Ipk_typ (at di/dt = 318V/1.5mH = 212 mA/us -> Fig 2 factor 1.13 * 210mA = 237 mA)
    ipk = 0.237
    l2 = 1.5e-3
    vf_d3 = 0.66 if i_ma == 0 else (0.68 if i_ma == 20 else 0.70)
    t_on = l2 * ipk / (v_dc_nom - vdc_nom) # 1.118 us
    t_off = l2 * ipk / (vdc_nom + vf_d3)    # 62.3 us
    q_pulse = 0.5 * ipk * (t_on + t_off)    # 7.52 uC
    f_sw = i_sec_tot / q_pulse

    # Power stage losses:
    p_mos_cond = (1.0/3.0) * (ipk**2) * t_on * f_sw * 33.5 # RDSon @ ~35C = 33.5 ohm
    p_mos_cap  = 0.5 * (8.0 + 10.0) * 1e-12 * (v_dc_nom**2) * f_sw # Coss(8pF) + Cj_D3_eff(10pF)
    p_mos_ovl  = 0.5 * v_dc_nom * ipk * 12e-9 * f_sw # turn-off overlap
    p_d3_cond  = 0.5 * ipk * t_off * f_sw * vf_d3
    p_d3_leak  = v_dc_nom * 0.2e-6 * (t_on * f_sw)
    p_l2_cu    = (1.0/3.0) * (ipk**2) * (t_on + t_off) * f_sw * 3.65 # MNR8065S152MT typ DCR = 3.65 ohm
    p_l2_core  = 0.8e-6 * f_sw # ~0.8 uJ core hysteresis loss per cycle
    p_cout_esr = ((1.0/3.0)*(ipk**2)*(t_on+t_off)*f_sw - i_sec_tot**2) * 0.15

    # UCC28880 HV bias + leakage + FB pull-up current:
    # INL = 58 uA, IFL = 72 uA, DRAIN_ILEAK (@323V, 35C) = 2.5 uA, I_FB_avg = 10.5 uA * (1 - f_sw/62e3)
    duty_burst = min(1.0, f_sw / 15000.0)
    i_ic_sup = 58e-6 + (72e-6 - 58e-6) * duty_burst
    i_fb_hv  = 10.5e-6 * (1.0 - 0.5 * duty_burst)
    p_ic_hv  = v_dc_nom * (i_ic_sup + 2.5e-6 + i_fb_hv)

    # Front-end losses (C1, C2 leakage ~ 2.5 uA typ steady-state each at 323V = 1.6 mW; MOV leak < 0.2uA = 0.05mW; R1 + D1/D2 + F1 + L1):
    p_hv_caps_mov = 1.65e-3
    p_bus = p_out + p_sec_ctrl + p_mos_cond + p_mos_cap + p_mos_ovl + p_d3_cond + p_d3_leak + p_l2_cu + p_l2_core + p_cout_esr + p_ic_hv
    i_dc_in = p_bus / v_dc_nom
    i_rms_in = i_dc_in * 3.6 # half-wave charging pulse crest factor
    p_rect_r1 = i_dc_in * 1.55 + (i_rms_in**2) * (33.0 + 0.256 + 1.8) + (i_dc_in**2) * 3.65
    p_in = p_bus + p_hv_caps_mov + p_rect_r1
    eff = 100.0 * p_out / p_in if i_ma > 0 else 0.0

    losses[f'{i_ma}mA'] = {
        'f_sw_kHz': round(f_sw / 1e3, 3),
        'P_out_mW': round(p_out * 1e3, 2),
        'P_ic_hv_mW': round(p_ic_hv * 1e3, 2),
        'P_mos_cond_mW': round(p_mos_cond * 1e3, 2),
        'P_mos_sw_mW': round((p_mos_cap + p_mos_ovl) * 1e3, 2),
        'P_d3_mW': round((p_d3_cond + p_d3_leak) * 1e3, 2),
        'P_l2_mW': round((p_l2_cu + p_l2_core) * 1e3, 2),
        'P_cout_mW': round(p_cout_esr * 1e3, 2),
        'P_sec_fb_mW': round(p_sec_ctrl * 1e3, 2),
        'P_frontend_mW': round((p_hv_caps_mov + p_rect_r1) * 1e3, 2),
        'P_in_mW': round(p_in * 1e3, 2),
        'Efficiency_pct': round(eff, 2),
    }
results['losses_230VAC'] = losses

print(json.dumps(results, indent=2))
