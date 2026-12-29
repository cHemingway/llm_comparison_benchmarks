import subprocess, numpy as np

# Exact IEC 61000-4-5 1.2/50us - 8/20us 2.0-ohm Combination Wave Generator
cwg_sub = """
.subckt CWG_1KV p m PARAMS: VCHG=1075
Cs n1 m 6.2u IC={VCHG}
Rs1 n1 n2 0.65
Lr n2 n3 9.5u IC=0
Rs2 n3 m 10.2
Rm n3 p 0.56
Cf p m 8n IC=0
.ends
"""

for mode in ['OC', 'SC']:
    load = "Rload out 0 10Meg" if mode=='OC' else "Vsc out 0 0"
    pr = "v(out)" if mode=='OC' else "i(Vsc)"
    cir = f"* {mode}\n{cwg_sub}\nX1 out 0 CWG_1KV VCHG=1075\n{load}\n.control\ntran 0.02u 120u uic\nwrdata /tmp/cwg_{mode}.dat {pr}\nquit\n.endc\n.end\n"
    open(f'/app/design/sim/cwg_{mode}.cir', 'w').write(cir)
    subprocess.check_output(['ngspice', '-b', f'/app/design/sim/cwg_{mode}.cir'], stderr=subprocess.STDOUT)

saved = {}
for mov_tol_name, v1ma, cbulk in [
    ('NOM', 430.0, 4.70),
    ('WC_HI_CLAMP', 473.0, 3.76),
    ('WC_LO_CLAMP', 387.0, 3.76),
]:
    for tag, v_mains_init, v_surge, v_cinit in [
        ('POS_PEAK', +357.8, +1075.0, 356.2),
        ('NEG_PEAK', -357.8, -1075.0, 356.2),
        ('POS_ON_NEG', -357.8, +1075.0, 351.2),
        ('NEG_ON_POS', +357.8, -1075.0, 356.2),
    ]:
        k_mov = v1ma / (0.001**0.0545)
        cir = f"""* PSU Surge Test ({mov_tol_name} {tag})
{cwg_sub}
Vmains ac_src 0 {v_mains_init}
Ccpl s_out L 18u IC=0
Xsurge s_out ac_src CWG_1KV VCHG={v_surge}
Rf1 L L_f1 0.256
Lf1 L_f1 L_FUSED 3n IC=0
Cmov L_FUSED 0 150p IC={v_mains_init}
Rmov L_FUSED n_mov 0.32
Bmov n_mov 0 I = tanh(v(n_mov)/5.0) * pow( min(abs(v(n_mov))/{k_mov:.3f}, 2.2), 18.35 )
Rr1 L_FUSED n_r1 33.0
Lr1 n_r1 AC_LIM 200n IC=0
.model D_US1M D(Is=5n N=1.85 Rs=0.25 Cjo=15p Vj=0.7 M=0.33 Tt=75n BV=1100 IBV=100u)
D1 AC_LIM D1_MID D_US1M
D2 D1_MID HV_UNFILT D_US1M
Rc1 HV_UNFILT n_c1 6.0
Cc1 n_c1 0 {cbulk}u IC={v_cinit}
Rl1 HV_UNFILT n_l1 3.65
Ll1 nl1_x HV_BUS 1.5m IC=0
V_l1 n_l1 nl1_x 0
Cl1p HV_UNFILT HV_BUS 12p
Rc2 HV_BUS n_c2 6.0
Cc2 n_c2 0 {cbulk}u IC={v_cinit}
Cc7 HV_BUS 0 10n IC={v_cinit}
.options reltol=1e-3 abstol=1e-6 vntol=1e-3 method=gear
.control
tran 0.05u 160u uic
wrdata /tmp/psu_surge.dat v(L_FUSED) i(Vmains) v(AC_LIM) v(D1_MID) v(HV_UNFILT) v(HV_BUS)
quit
.endc
.end
"""
        open('/app/design/sim/psu_surge.cir', 'w').write(cir)
        subprocess.check_output(['ngspice', '-b', '/app/design/sim/psu_surge.cir'], stderr=subprocess.STDOUT)
        dat = np.loadtxt('/tmp/psu_surge.dat')
        t = dat[:,0]
        v_lf = dat[:,1]
        i_f1 = -dat[:,3]
        v_aclim = dat[:,5]
        v_d1m = dat[:,7]
        v_c1 = dat[:,9]
        v_c2 = dat[:,11]
        i_r1 = (v_lf - v_aclim) / 33.0
        i2t_f1 = np.trapezoid(i_f1**2, t)
        er1 = np.trapezoid((i_r1**2)*33.0, t)
        piv_tot = np.max(v_c1 - v_aclim)
        piv_d1 = np.max(v_d1m - v_aclim)
        piv_d2 = np.max(v_c1 - v_d1m)
        print(f"{mov_tol_name:12s} {tag:11s}: Vclamp={np.max(np.abs(v_lf)):6.1f}V | If1_pk={np.max(np.abs(i_f1)):5.1f}A I2t(F1)={i2t_f1:.3f}A2s | Ir1_pk={np.max(np.abs(i_r1)):4.1f}A Er1={er1:.3f}J | VC1_pk={np.max(v_c1):5.1f}V | PIV_tot={piv_tot:6.1f}V (D1={piv_d1:5.1f}V, D2={piv_d2:5.1f}V)")
        if mov_tol_name == 'WC_HI_CLAMP' and tag in ('POS_PEAK', 'NEG_PEAK'):
            saved[f"{tag}_t_us"] = t * 1e6
            saved[f"{tag}_vlf"] = v_lf
            saved[f"{tag}_if1"] = i_f1
            saved[f"{tag}_vc1"] = v_c1
            saved[f"{tag}_piv"] = v_c1 - v_aclim

np.savez('/tmp/surge_waveforms.npz', **saved)
print("Saved /tmp/surge_waveforms.npz.")
