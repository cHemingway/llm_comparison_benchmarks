s = open('/app/design/sim/run_converter_and_emi.py').read()
# Replace u(...) with smooth step stp(...) and fix ATL431 minimum cathode voltage (1.9V saturation!)
header_funcs = """.func stp(x) {0.5*(1.0 + tanh(200.0*(x)))}
"""
s = s.replace(".param VAC_RMS", header_funcs + ".param VAC_RMS")
s = s.replace("Bhvin HV_BUS SW I = 61u + 14u * (1 - u(v(FB_SW, SW) - 1.02))",
              "Bhvin HV_BUS SW I = (61u + 14u * stp(1.02 - v(FB_SW, SW))) * stp(v(HV_BUS, SW) - 25.0)")
s = s.replace("Bq 0 q_lat I = 2m * u(v(osc_clk)-4.0) * u(1.02 - v(FB_SW,SW)) * u(0.5 - v(osc_dly)) - 5m * (u(i(Vsense) - {ILIM_PK}) + u(1.0 - v(osc_clk)))",
              "Bq 0 q_lat I = 4m * stp(v(osc_clk)-4.0) * stp(1.02 - v(FB_SW,SW)) * stp(1.5 - v(osc_dly)) * stp(v(HV_BUS,SW)-30.0) - 12m * (stp(i(Vsense) - {ILIM_PK}) + stp(1.0 - v(osc_clk)))")
s = s.replace("Batl K_431 0 I = 20u + uramp((v(FB_REF) - {VREF_VAL}) * 0.15)",
              "Batl K_431 0 I = (20u + uramp(v(FB_REF) - {VREF_VAL}) * 0.25) * stp(v(K_431) - 1.90)")
open('/app/design/sim/run_converter_and_emi.py', 'w').write(s)
