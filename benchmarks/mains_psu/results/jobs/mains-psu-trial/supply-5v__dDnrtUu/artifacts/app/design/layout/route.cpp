#include <bits/stdc++.h>
using namespace std; typedef double D;
const D GR=.05; int N,K; D cl[16][16]; const char*NN[]={"L","LF","AC","N","HV1","HV2","SW","CS","VCC","FBK","5V"};
struct P{int n;D x,y,w,h;};struct C{string r;vector<P>p;D bx,by;};vector<C>c;
struct Sh{int t;int n;int lay;D x0,y0,x1,y1,r;int own;}; // t0 rect, t1 capsule ; lay 0 top 1 bot 2 both
D bx0,by0,bx1,by1;int W,H;
vector<Sh> pads,cu; D hwn[16]={.25,.25,.2,.2,.2,.2,.2,.125,.125,.125,.2};
D dist(const Sh&s,D x,D y){if(s.t==0){D dx=max(0.,max(s.x0-x,x-s.x1)),dy=max(0.,max(s.y0-y,y-s.y1));return sqrt(dx*dx+dy*dy);}
 D vx=s.x1-s.x0,vy=s.y1-s.y0,L=vx*vx+vy*vy,t=L?max(0.,min(1.,((x-s.x0)*vx+(y-s.y0)*vy)/L)):0;return max(0.,hypot(x-s.x0-t*vx,y-s.y0-t*vy)-s.r);}
const D VR=.25;
struct RT{int n;vector<Sh>s;};
bool routeNet(int n,vector<Sh>&all,vector<Sh>&out,mt19937&rg,D noise,const vector<float>&hist,D&cost,vector<char>*soft){
 int S=W*H;vector<char> bl(2*S,0),bv(S,0),nv(S,0);D hw=hwn[n];
 auto paint=[&](const Sh&s,D m,vector<char>&g,int off){int i0=max(0,(int)floor((min(s.x0,s.x1)-s.r-m-bx0)/GR)),i1=min(W-1,(int)ceil((max(s.x0,s.x1)+s.r+m-bx0)/GR)),j0=max(0,(int)floor((min(s.y0,s.y1)-s.r-m-by0)/GR)),j1=min(H-1,(int)ceil((max(s.y0,s.y1)+s.r+m-by0)/GR));
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++)if(!g[off+j*W+i]&&dist(s,bx0+i*GR,by0+j*GR)<m-1e-6)g[off+j*W+i]=1;};
 for(auto&s:all){if(s.n==n){if(s.own==0&&s.lay!=2)paint(s,VR+.05,nv,0);continue;}D k=cl[n][s.n];bool pre=k>=1.4;
  for(int l=0;l<2;l++)if(s.lay==2||s.lay==l||pre)paint(s,k+hw,bl,l*S);paint(s,k+VR,bv,0);if(s.own==0)paint(s,VR+.1,nv,0);}
 D em=.3+hw-.0;for(int j=0;j<H;j++)for(int i=0;i<W;i++){D x=i*GR,y=j*GR;D e=min(min(x,y),min(bx1-bx0-x,by1-by0-y));if(e<em-1e-6){bl[j*W+i]=bl[S+j*W+i]=1;}if(e<.3+VR-1e-6)bv[j*W+i]=1;}
 // components
 vector<Sh> T;for(auto&s:all)if(s.n==n&&s.own==0)T.push_back(s);int m=T.size();if(m<2)return true;vector<int>comp(m);iota(comp.begin(),comp.end(),0);
 vector<Sh> mine; vector<char> inT(2*S,0);
 auto mark=[&](const Sh&s){for(int l=0;l<2;l++)if(s.lay==2||s.lay==l)paint(s,.03,inT,l*S);};
 mark(T[0]);vector<char>done(m,0);done[0]=1;int left=m-1;
 vector<float> d(2*S);vector<int> pr(2*S);
 while(left){vector<char> tg(2*S,0);for(int q=0;q<m;q++)if(!done[q]){Sh s=T[q];D sh=min(.0,0.);(void)sh;for(int l=0;l<2;l++)if(s.lay==2||s.lay==l){vector<char>&g=tg;paint(s,.001,g,l*S);}}
  fill(d.begin(),d.end(),1e18f);priority_queue<pair<float,int>,vector<pair<float,int>>,greater<>>pq;
  for(int k=0;k<2*S;k++)if(inT[k]){d[k]=0;pr[k]=-1;pq.push({0,k});}
  int hit=-1;static const int dx[]={1,-1,0,0,1,1,-1,-1},dy[]={0,0,1,-1,1,-1,1,-1};
  while(!pq.empty()){auto[f,k]=pq.top();pq.pop();if(f>d[k])continue;if(tg[k]){hit=k;break;}int l=k/S,q=k%S,i=q%W,j=q/W;
   for(int e=0;e<8;e++){int a=i+dx[e],b=j+dy[e];if(a<0||b<0||a>=W||b>=H)continue;int z=l*S+b*W+a;if(bl[z]&&!tg[z]&&!inT[z])continue;if(bl[z]&&!inT[z]&&tg[z]){} D st=(e<4?1:1.4142);float nd=f+st*(1+hist[z])*(1);if(nd<d[z]){d[z]=nd;pr[z]=k;pq.push({nd,z});}}
   int z=(1-l)*S+q;if(!bv[q]&&!nv[q]){float nd=f+(n==3?14:22);if(nd<d[z]){d[z]=nd;pr[z]=k;pq.push({nd,z});}}}
  if(hit<0)return false;cost+=d[hit];
  vector<int> path;for(int k=hit;k!=-1;k=pr[k])path.push_back(k);
  auto X=[&](int k){return bx0+(k%S%W)*GR;};auto Y=[&](int k){return by0+(k%S/W)*GR;};
  size_t a=0;while(a+1<path.size()){int k=path[a],k2=path[a+1];if(k/S!=k2/S){Sh v{1,n,2,X(k),Y(k),X(k),Y(k),VR,2};mine.push_back(v);mark(v);a++;continue;}
   size_t b=a+1;D ux=X(k2)-X(k),uy=Y(k2)-Y(k);while(b+1<path.size()&&path[b+1]/S==k/S&&fabs(X(path[b+1])-X(path[b])-ux)<1e-6&&fabs(Y(path[b+1])-Y(path[b])-uy)<1e-6)b++;
   Sh t{1,n,k/S,X(k),Y(k),X(path[b]),Y(path[b]),hw,1};mine.push_back(t);Sh u=t;u.r=0;mark(u);a=b;}
  // mark targets touched
  for(int q=0;q<m;q++)if(!done[q]){int l=hit/S;D x=X(hit),y=Y(hit);if((T[q].lay==2||T[q].lay==l)&&dist(T[q],x,y)<.002){done[q]=1;left--;mark(T[q]);}}
 }
 for(auto&s:mine)out.push_back(s);return true;}
int main(int ac,char**av){ifstream f(av[1]);D m=atof(av[3]);f>>N>>K;for(int i=0;i<K;i++)for(int j=0;j<K;j++){f>>cl[i][j];}
 for(int i=0;i<N;i++){C q;int n;f>>q.r>>n>>q.bx>>q.by;for(int k=0;k<n;k++){P p;f>>p.n>>p.x>>p.y>>p.w>>p.h;q.p.push_back(p);}c.push_back(q);}
 ifstream g(av[2]);D a0,a1,a2;g>>a0>>a1>>a2;if(a0>9000){printf("FAIL none\n");return 0;}bx0=by0=1e9;bx1=by1=-1e9;
 for(int i=0;i<N;i++){string r;D x,y;int o;g>>r>>x>>y>>o;auto rot=[&](D X,D Y,D w,D h){for(int k=0;k<o;k++){D t=X;X=-Y;Y=t;}if(o&1)swap(w,h);return Sh{0,0,0,x+X-w/2,y+Y-h/2,x+X+w/2,y+Y+h/2,0,0};};
  Sh b=rot(0,0,c[i].bx,c[i].by);auto ext=[&](Sh&s,D m){bx0=min(bx0,s.x0-m);by0=min(by0,s.y0-m);bx1=max(bx1,s.x1+m);by1=max(by1,s.y1+m);};ext(b,.1);
  for(auto&q:c[i].p){Sh s=rot(q.x,q.y,q.w,q.h);ext(s,.3);s.n=q.n;if(r[0]=='W'){s.t=1;D X=(s.x0+s.x1)/2,Y=(s.y0+s.y1)/2;s.x0=s.x1=X;s.y0=s.y1=Y;s.r=q.w/2;s.lay=2;}pads.push_back(s);}}
 W=(bx1-bx0)/GR+1.5;H=(by1-by0)/GR+1.5;int sd=ac>4?atoi(av[4]):1;D secs=ac>5?atof(av[5]):20;mt19937 rg(sd);auto t0=chrono::steady_clock::now();
 vector<int> ord={0,1,2,4,7,8,9,6,5,10,3};if(sd>1)shuffle(ord.begin()+2,ord.end(),rg);vector<Sh> best;D bc=1e18;int bf=99;int tries=0;vector<float> hist(2*W*H,0);
 while(chrono::duration<D>(chrono::steady_clock::now()-t0).count()<secs){tries++;vector<Sh> all=pads,o;D cost=0;int fail=0;vector<int> F;
  for(int n:ord){vector<Sh>q;if(routeNet(n,all,q,rg,0,hist,cost,0)){for(auto&s:q){all.push_back(s);o.push_back(s);}}else{fail++;F.push_back(n);}}
  if(fail<bf||(fail==bf&&cost<bc)){bf=fail;bc=cost;best=o;if(getenv("V"))fprintf(stderr,"try %d fail %d cost %.0f\n",tries,fail,cost);}
  if(tries%15==14){shuffle(ord.begin()+2,ord.end(),rg);}else if(fail){for(int n:F){auto p=find(ord.begin(),ord.end(),n);int i=p-ord.begin();ord.erase(p);ord.insert(ord.begin()+(i?rg()%i:0),n);}}
  else {int i=rg()%ord.size(),j=rg()%ord.size();swap(ord[i],ord[j]);if(tries>12&&bf==0&&ac<=6)break;}
 }
 printf("%s fail %d cost %.0f size %.3f x %.3f area %.1f\n",bf?"FAIL":"OK",bf,bc,bx1-bx0,by1-by0,(bx1-bx0)*(by1-by0));printf("BOX %.4f %.4f %.4f %.4f\n",bx0,by0,bx1,by1);
 for(auto&s:best){if(s.own==2)printf("VIA %s %.3f %.3f\n",NN[s.n],s.x0,s.y0);else printf("SEG %s %d %.3f %.3f %.3f %.3f %.3f\n",NN[s.n],s.lay,s.x0,s.y0,s.x1,s.y1,2*s.r);}
}
