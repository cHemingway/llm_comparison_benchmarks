// Time-domain model mains -> 5 V with cycle-level BP2525AHL behaviour (datasheet values). args: key=value
#include <cstdio>
#include <cmath>
#include <map>
#include <string>
#include <algorithm>
#include <cstdlib>
using namespace std; typedef map<string,double> M;
double BV[]={0,50,100,150,200,250,300,350,400,500,650},BF[]={1,.97,.88,.76,.63,.52,.43,.36,.31,.24,.18};
double bf(double v){v=fabs(v);for(int i=0;i<10;i++)if(v<BV[i+1])return BF[i]+(BF[i+1]-BF[i])*(v-BV[i])/(BV[i+1]-BV[i]);return .18;}
// US1MW typical curve (datasheet fig.3): 1 mA .55, 10 mA .71, 0.1 A 1.00, 1 A 1.48
double LI[]={-9.21,-6.908,-4.605,-2.303,0},LV[]={.45,.55,.71,1.0,1.48};
double vf(double i,double s){double x=log(max(i,1e-4));int k=x<LI[1]?0:x<LI[2]?1:x<LI[3]?2:3;return LV[k]+(LV[k+1]-LV[k])*(x-LI[k])/(LI[k+1]-LI[k])+s;}
double inv(double v){if(v<=LV[0])return 0;int k=v<LV[1]?0:v<LV[2]?1:v<LV[3]?2:3;return exp(LI[k]+(LI[k+1]-LI[k])*(v-LV[k])/(LV[k+1]-LV[k]));}
int main(int c,char**a){ M p={{"Vac",230},{"R1",474},{"R2",47},{"C1",100e-9},{"C2",300e-9},{"k",1},{"L",1e-3},{"dcr",5.8},{"Rds",35},{"Rcs",1},{"vcs",.2},{"vref",5.2},{"fmax",35e3},{"Cj",45e-12},{"Co",44e-6},{"esr",.003},{"Rpre",2000},{"Io",.05},{"res",0},{"T",.4},{"iop",.15e-3},{"dv2",0},{"dv3",0},{"dv4",0},{"td",100e-9},{"tx",20e-9},{"ph",0},{"dump",0},{"light",1},{"Cv",2.2e-6},{"ea",0},{"ev",0}};
 for(int i=1;i<c;i++){string s=a[i];auto e=s.find('=');p[s.substr(0,e)]=atof(s.substr(e+1).c_str());}
#define P(x) double x=p[#x]
 P(Vac);P(R1);P(R2);P(C1);P(C2);P(k);P(L);P(dcr);P(Rds);P(Rcs);P(vcs);P(vref);P(fmax);P(Cj);P(Co);P(esr);P(Rpre);P(Io);P(res);P(T);P(iop);P(dv2);P(dv3);P(dv4);P(td);P(tx);P(ph);P(dump);P(light);P(Cv);P(ea);P(ev);double band=.03;
 double dt=25e-9,vp=Vac*sqrt(2),w=2*M_PI*50; double v1=0,v2=0,il=0,vc=0,vo=0,ton=-1,last=-1,tstop=-1,t=0; bool on=false,run=false; long n=0,sw=0; double t0=T-.1,Tup=-1,vmax=0,vomx=0;
 map<string,double>E; double omin=9,omax=0,oavg=0,bmin=999,bmax=0,ipk=0,ipkall=0,irms=0,trip=0,trun=0,olp=0,lim=0; long m=0; FILE*f=dump?fopen("dump.txt","w"):0; double Pin=0,Pout=0,vlo=9,vhi=0,rip=0,tw=0,capp=0;
 for(;t<T;t+=dt,n++){
  if(n%8==0){ // slow states, 200 ns
   double h=8*dt,vs=vp*sin(w*t+ph),i1=max(0.,(vs-.75-v1)/R1),i2=(v1-v2)/R2; v1+=(i1-i2)*h/(C1*k*bf(v1)); v2+=i2*h/(C2*k*bf(v2));
   if(t>t0){Pin+=vs*i1*h;E["R1+F1"]+=i1*i1*R1*h;E["R2"]+=i2*i2*R2*h;E["D1"]+=.75*i1*h;irms+=i1*i1*h;}
  }
  if(!run){ if(v2>24&&vc<3.5){double ic=3e-3;vc+=ic*dt/Cv;v2-=ic*dt/(C2*k*bf(v2));} else if(vc>=3.5){run=true;trun=t;} }
  else if(vc<2.9&&v2>24){vc+=3e-3*dt/Cv;}
  if(run)vc-=iop*dt/Cv; double sf=(t-trun)<63/fmax?.4:(t-trun)<127/fmax?.7:1;
  if(run&&!on&&vc<vref+(ea>0?band/2:0)&&t-last>=1/fmax&&v2>24){on=true;last=t;tstop=-1;sw++;v2-=.5*Cj*v2/(C2*k*bf(v2));if(t>t0)E["Coss"]+=.5*Cj*v2*v2;{double g=ea>0?min(1.,max(.4,.4+.6*(vref+band/2-vc)/band)):light;lim=vcs*sf*g/Rcs;}}
  double vsw; double iload=res>0?vo/res:Io*min(1.,vo/2.);
  if(on){vsw=v2-il*(Rds+Rcs);v2-=il*dt/(C2*k*bf(v2)); if(tstop<0&&il>=lim&&t-last>250e-9)tstop=t+td; if((tstop>0&&t>=tstop)||t-last>.64/fmax){on=false;if(ev>0&&t>T-.02)fprintf(stderr,"%.9g %.9g %.5g %.5g\n",last,t,v2,il);double e=.5*v2*il*tx;v2-=e/v2/(C2*k*bf(v2));if(t>t0)E["turn-off"]+=e;}
   if(t>t0){E["U1 Rds"]+=il*il*Rds*dt;E["R3"]+=il*il*Rcs*dt;}}
  else if(il>0){double v=vf(il,dv2);vsw=-v;if(t>t0)E["D2"]+=v*il*dt;double r=vo+v-vc-(.17+dv4); if(r>.45){double i3=min(min(inv(r-dv3),.2),il); if(i3>0){vc+=i3*dt/Cv;vo-=i3*dt/Co;if(t>t0)E["D3+D4+VCC"]+=i3*r*dt+0;}}}
  else vsw=vo;
  double di=(vsw-vo-il*dcr)/L*dt; il+=di; if(!on&&il<0)il=0; if(t>t0)E["L1 DCR"]+=il*il*dcr*dt;
  vo+=(il-iload-vo/Rpre)*dt/Co; double vout=vo+esr*(il-iload);
  ipkall=max(ipkall,il); vomx=max(vomx,vout); if(Tup<0&&vo>4.5)Tup=t;
  if(t>t0){Pout+=vout*iload*dt;E["R4 preload"]+=vo*vo/Rpre*dt;E["U1 supply"]+=vc*iop*dt;omin=min(omin,vout);omax=max(omax,vout);oavg+=vout*dt;bmin=min(bmin,v2);bmax=max(bmax,v2);ipk=max(ipk,il);m++;
   if(floor(t/1e-3)!=tw){if(vhi>0)rip=max(rip,vhi-vlo);tw=floor(t/1e-3);vlo=9;vhi=0;}vlo=min(vlo,vout);vhi=max(vhi,vout);}
  if(f&&n%(int)dump==0)fprintf(f,"%.7g %.5g %.5g %.5g %.5g %.5g %.5g\n",t,vp*sin(w*t+ph),v2,vsw,il,vout,vc);
  static long s0=0; if(t<=t0)s0=sw; p["s0"]=s0;
 }
 double q=.1; printf("{\"pin_mW\":%.2f,\"pout_mW\":%.2f,\"eff\":%.4f,\"vo_min\":%.3f,\"vo_max\":%.3f,\"vo_avg\":%.3f,\"ripple_mV\":%.1f,\"bus_min\":%.1f,\"bus_max\":%.1f,\"ipk_mA\":%.1f,\"ipk_start_mA\":%.1f,\"vo_peak_all\":%.3f,\"t_up_ms\":%.2f,\"irms_mA\":%.2f,\"fsw_kHz\":%.2f,\"loss\":{",Pin/q*1e3,Pout/q*1e3,Pout/Pin,omin,omax,oavg/q,1e3*rip,bmin,bmax,ipk*1e3,ipkall*1e3,vomx,Tup*1e3,sqrt(irms/q)*1e3,(sw-p["s0"])/q/1e3);
 bool g=0;double s=0;for(auto&x:E){printf("%s\"%s\":%.2f",g?",":"",x.first.c_str(),x.second/q*1e3);g=1;s+=x.second/q*1e3;}printf("},\"loss_sum\":%.2f}\n",s);
}
