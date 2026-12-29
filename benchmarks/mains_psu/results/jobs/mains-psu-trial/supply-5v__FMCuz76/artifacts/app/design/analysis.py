import math
for io,ir,f,iq in [(0,.02305,.44,58),(.02,.06236,3.28,64),(.05,.09431,7.36,72)]:
 ia=io+.0033
 loss=[16.5,1e3*(1.03*ia+.27*ir**2),1e3*ir**2*7.8,1e3*ir**2*44*6.5/318,3.5*f,(iq+104+6)*.318,10*.318+1,6 if io else 1,2*f,1000*.032*(ir**2-ia**2)]
 print([round(q,2)for q in loss],round(sum(loss)+5000*io,2),round(io*5000/(sum(loss)+5000*io),4))
for pk,tau in [(1037,68.22),(1144,89)]:
 for c in [7.52,6.76]:
  v=358;Em=Ef=0
  for i in range(20000):
   u=pk*math.exp(-i*.05/tau)
   v+=max(0,358+u-v)*.05/(136.71*c)
   Em+=max(0,358+u-387)/95*710*.05e-6
   Ef+=max(0,358+u-387)**2/93*.05e-6
  print(pk,tau,c,v,Em,Ef)
print((2.483-.034-.005-.004)*(1+.98/1.02),(2.507+.034+.005)*(1+1.02/.98)+.015)
