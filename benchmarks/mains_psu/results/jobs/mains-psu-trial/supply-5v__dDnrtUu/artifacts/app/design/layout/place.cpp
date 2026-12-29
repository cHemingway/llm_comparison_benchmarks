#include <bits/stdc++.h>
using namespace std; typedef double D;
struct R{D x0,y0,x1,y1;}; struct P{int n;D x,y,w,h;}; struct C{string r;vector<P> p;D bx,by;};
int N,K; D cl[16][16]; vector<C> c; struct S{D x,y;int o;};
static inline D gap(const R&a,const R&b){D dx=max(0.,max(a.x0-b.x1,b.x0-a.x1)),dy=max(0.,max(a.y0-b.y1,b.y0-a.y1));
 if(dx==0&&dy==0){D ox=min(a.x1,b.x1)-max(a.x0,b.x0),oy=min(a.y1,b.y1)-max(a.y0,b.y0);return -min(ox,oy);} return sqrt(dx*dx+dy*dy);}
struct G{R b;vector<R> p;};
G geo(int i,const S&s){G g;auto rot=[&](D x,D y,D w,D h){D X=x,Y=y;for(int k=0;k<s.o;k++){D t=X;X=-Y;Y=t;}if(s.o&1)swap(w,h);return R{s.x+X-w/2,s.y+Y-h/2,s.x+X+w/2,s.y+Y+h/2};};
 g.b=rot(0,0,c[i].bx,c[i].by);for(auto&q:c[i].p)g.p.push_back(rot(q.x,q.y,q.w,q.h));return g;}
D pairv(int i,int j,const G&a,const G&b){D v=0;if(gap(a.b,b.b)>2.2+4)return 0;D g=gap(a.b,b.b);const D bg=.2;bool ho=c[i].r[0]=='W'||c[j].r[0]=='W';if(g<bg&&!ho)v+=bg-g+ (g<0?-g:0);
 for(size_t k=0;k<a.p.size();k++){for(size_t l=0;l<b.p.size();l++){int m=c[i].p[k].n,n=c[j].p[l].n;D r=m==n?.2:cl[m][n];D q=gap(a.p[k],b.p[l]);if(q<r)v+=r-q;}
  D q=gap(a.p[k],b.b);if(q<.15)v+=.15-q;}
 for(auto&r:b.p){D q=gap(r,a.b);if(q<.15)v+=.15-q;}return v;}
D wt[16]={1,1.2,1,.35,1.2,1.0,1.8,2.5,2.2,2.2,.5};
int main(int ac,char**av){unsigned seed=atoi(av[1]);D secs=atof(av[2]),lam=atof(av[3]);ifstream f(av[4]);f>>N>>K;for(int i=0;i<K;i++)for(int j=0;j<K;j++)f>>cl[i][j];
 for(int i=0;i<N;i++){C q;int n;f>>q.r>>n>>q.bx>>q.by;for(int k=0;k<n;k++){P p;f>>p.n>>p.x>>p.y>>p.w>>p.h;q.p.push_back(p);}c.push_back(q);}
 mt19937 r(seed);auto U=[&]{return r()/4294967296.0;};vector<S> s(N),best;vector<G> g(N);for(int i=0;i<N;i++){s[i]={U()*20,U()*14,(int)(r()%4)};}
 D TM=40;if(ac>5){ifstream w(av[5]);D a,b,cc;w>>a>>b>>cc;for(int i=0;i<N;i++){string q;w>>q>>s[i].x>>s[i].y>>s[i].o;}TM=atof(av[6]);}for(int i=0;i<N;i++)g[i]=geo(i,s[i]);
 vector<vector<D>> V(N,vector<D>(N,0));D tv=0;for(int i=0;i<N;i++)for(int j=0;j<i;j++)tv+=V[i][j]=V[j][i]=pairv(i,j,g[i],g[j]);
 D CA=0;auto obj=[&](D&A){R b{1e9,1e9,-1e9,-1e9};static D nx0[16],nx1[16],ny0[16],ny1[16];for(int k=0;k<K;k++){nx0[k]=ny0[k]=1e9;nx1[k]=ny1[k]=-1e9;}
  for(int i=0;i<N;i++){auto e=[&](const R&q,D m){b.x0=min(b.x0,q.x0-m);b.y0=min(b.y0,q.y0-m);b.x1=max(b.x1,q.x1+m);b.y1=max(b.y1,q.y1+m);};e(g[i].b,.1);
   for(size_t k=0;k<g[i].p.size();k++){auto&q=g[i].p[k];e(q,.3);int n=c[i].p[k].n;D x=(q.x0+q.x1)/2,y=(q.y0+q.y1)/2;nx0[n]=min(nx0[n],x);nx1[n]=max(nx1[n],x);ny0[n]=min(ny0[n],y);ny1[n]=max(ny1[n],y);}}
  A=(b.x1-b.x0)*(b.y1-b.y0);D w=0;for(int k=0;k<K;k++)w+=wt[k]*(nx1[k]-nx0[k]+ny1[k]-ny0[k]);D ar=max((b.x1-b.x0)/(b.y1-b.y0),(b.y1-b.y0)/(b.x1-b.x0));return A+lam*w+(ar>2.2?50*(ar-2.2):0);};
 D A;CA=obj(A);D bestc=1e18,bA=0,bv=0;auto t0=chrono::steady_clock::now();long it=0;D T=30,pw=5,fr=0;
 while(1){if((it++&1023)==0){fr=chrono::duration<D>(chrono::steady_clock::now()-t0).count()/secs;if(fr>=1)break;D cyc=fr<.7?fr/.7:fmod((fr-.7)/.1,1.0);T=fr<.7?TM*pow(.1/TM,cyc):min(4.,TM*.6)*pow(.02,cyc);pw=8+120*min(1.,fr/.8);}
  int i=r()%N,j=-1;S o=s[i],oj;D u=U();if(u<.70){D m=max(.04,3*sqrt(T/40));s[i].x+=(U()-.5)*2*m;s[i].y+=(U()-.5)*2*m;}else if(u<.8)s[i].o=(s[i].o+1+r()%3)%4;else if(u<.9){j=r()%N;if(j==i)continue;oj=s[j];swap(s[i].x,s[j].x);swap(s[i].y,s[j].y);}else{s[i].x+=(U()-.5)*16;s[i].y+=(U()-.5)*10;}
  G gi=g[i],gj;g[i]=geo(i,s[i]);if(j>=0){gj=g[j];g[j]=geo(j,s[j]);}
  D nv=0,ov=0;static D ni[64],nj[64];for(int k=0;k<N;k++){if(k!=i){ni[k]=pairv(i,k,g[i],g[k]);nv+=ni[k];ov+=V[i][k];}}
  if(j>=0)for(int k=0;k<N;k++)if(k!=j&&k!=i){nj[k]=pairv(j,k,g[j],g[k]);nv+=nj[k];ov+=V[j][k];}
  D nA,nc=obj(nA);D d=nc-CA+pw*(nv-ov);if(d<=0||U()<exp(-d/T)){CA=nc;A=nA;tv+=nv-ov;for(int k=0;k<N;k++)if(k!=i)V[i][k]=V[k][i]=ni[k];if(j>=0)for(int k=0;k<N;k++)if(k!=j&&k!=i)V[j][k]=V[k][j]=nj[k];
   if(fr>.5&&tv<.02&&nc<bestc){bestc=nc;best=s;bA=nA;bv=tv;}}
  else{s[i]=o;g[i]=gi;if(j>=0){s[j]=oj;g[j]=gj;}}}
 if(best.empty()){printf("9999\n");return 0;}
 printf("%.2f %.2f %.3f\n",bestc,bA,bv);for(int i=0;i<N;i++)printf("%s %.4f %.4f %d\n",c[i].r.c_str(),best[i].x,best[i].y,best[i].o);}
