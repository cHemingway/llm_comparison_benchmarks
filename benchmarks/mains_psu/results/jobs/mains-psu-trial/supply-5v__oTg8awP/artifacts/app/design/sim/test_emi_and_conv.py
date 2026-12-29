import subprocess, numpy as np

# 1. Re-run EMI with C7 = 10nF 1kV (CC1206KKX7RCBB103, C107192) and realistic Class-II 40cm EN 55014-1 stray capacitances (C_cm_sw=0.15pF, C_cm_out=2pF, C_cm_n=2pF)
s_emi = open('/app/design/sim/emi_en55014.cir').read()
s_emi = s_emi.replace('C_cm_sw SW 0 2.0p', 'C_cm_sw SW 0 0.15p')
s_emi = s_emi.replace('C_cm_out OUT5V 0 4.0p', 'C_cm_out OUT5V 0 2.0p')
s_emi = s_emi.replace('C_cm_n N_eut 0 4.0p', 'C_cm_n N_eut 0 2.0p')
s_emi = s_emi.replace('Cc7 nc7b N_eut 2.2n IC=319.8', 'Cc7 nc7b N_eut 10n IC=319.8')
open('/app/design/sim/emi_en55014.cir', 'w').write(s_emi)
subprocess.check_output(['ngspice', '-b', '/app/design/sim/emi_en55014.cir'], stderr=subprocess.STDOUT)

dat = np.loadtxt('/tmp/emi_lisn.dat')
t_uni = np.arange(0.5e-3, 2.5e-3, 10e-9)
vl_u = np.interp(t_uni, dat[:,0], dat[:,1])
vn_u = np.interp(t_uni, dat[:,0], dat[:,3])
win = np.hanning(len(t_uni))
freqs = np.fft.rfftfreq(len(t_uni), d=10e-9)
spec_l = (np.abs(np.fft.rfft((vl_u - vl_u.mean()) * win)) / (len(t_uni) * np.mean(win))) * np.sqrt(2)
spec_n = (np.abs(np.fft.rfft((vn_u - vn_u.mean()) * win)) / (len(t_uni) * np.mean(win))) * np.sqrt(2)

mask = (freqs >= 150e3) & (freqs <= 30e6)
f_band = freqs[mask]
kernel = np.ones(18) # 9 kHz RBW power sum (conservative Peak/QP upper bound!)
pk_l_db = 20 * np.log10(np.maximum(np.sqrt(np.convolve(spec_l**2, kernel, mode='same')[mask]) * 1e6, 1e-3))
pk_n_db = 20 * np.log10(np.maximum(np.sqrt(np.convolve(spec_n**2, kernel, mode='same')[mask]) * 1e6, 1e-3))
# Single-harmonic max in 9 kHz window for narrowband / Average detector
from scipy.ndimage import maximum_filter1d
av_l_db = 20 * np.log10(np.maximum(maximum_filter1d(spec_l, size=18)[mask] * 1e6, 1e-3))
av_n_db = 20 * np.log10(np.maximum(maximum_filter1d(spec_n, size=18)[mask] * 1e6, 1e-3))

qp_lim = np.where(f_band < 500e3, 66.0 - 10.0 * np.log10(f_band/150e3)/np.log10(500/150), np.where(f_band <= 5e6, 56.0, 60.0))
av_lim = np.where(f_band < 500e3, 59.0 - 13.0 * np.log10(f_band/150e3)/np.log10(500/150), np.where(f_band <= 5e6, 46.0, 50.0))

np.savez('/app/design/sim/emi_results.npz', f=f_band, pk_l_db=pk_l_db, pk_n_db=pk_n_db, av_l_db=av_l_db, av_n_db=av_n_db, qp_lim=qp_lim, av_lim=av_lim)
print(f"EMI QP Margin: Line = {(qp_lim - pk_l_db).min():+.1f} dB (max {pk_l_db.max():.1f} dBuV), Neutral = {(qp_lim - pk_n_db).min():+.1f} dB (max {pk_n_db.max():.1f} dBuV)")
print(f"EMI AV Margin: Line = {(av_lim - av_l_db).min():+.1f} dB (max {av_l_db.max():.1f} dBuV), Neutral = {(av_lim - av_n_db).min():+.1f} dB (max {av_n_db.max():.1f} dBuV)")
