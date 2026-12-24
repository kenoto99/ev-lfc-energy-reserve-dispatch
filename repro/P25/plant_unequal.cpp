#include <algorithm>
#include <cmath>
#include <array>
#include <random>
#include <vector>
using namespace std;
using X=array<double,8>;
double clip(double x,double m){return clamp(x,-m,m);}
X add(X x,X v,double h){for(int i=0;i<8;i++)x[i]+=h*v[i];return x;}
extern "C" void sim(double *p,double *o,double *tr){
 double kp=p[0],ki=p[1],share=p[2],droop=p[3],aw=p[4],T=p[5],delay=p[6],a=p[7],b=p[8],db=p[9],rate=p[10],te=p[11],load=p[12],kind=p[13],dt=p[14];
 int period=lround(T/dt),lag=lround(delay/dt);
 const double rho=p[26],S[2]={1,rho},G[2]={.08,p[27]},TT[2]={.3,p[28]};
 X x{}; double j[2]={},u[2]={},pending=0,remote=0,local=0;
 double uprev[2]={};vector<float> R[2];R[0].reserve(80000);R[1].reserve(80000);o[37]=1e9;
 double soc=p[17],capacity=p[18],history[4]={};
 mt19937 gen((unsigned)p[20]);normal_distribution<double> noise;
 o[7]=o[8]=soc;
 double hist[1200]={}; int age=lround(p[23]/dt);
 for(int n=0;n<lround(180/dt);n++){
 double t=n*dt;int r=n%period;
 double l1=t<12?0:load,l2=0;
 if(kind==1 && t>=72)l1=0;
 if(kind==2){if(t>=48)l2=.6*load;if(t>=96)l1=-.35*load;}
 if(kind==3 && t>=12){l1*=.65+.25*sin(.18*(t-12))+.1*sin(.41*(t-12));l2=-.3*load*sin(.11*(t-12));}
 double ace[2]={.425*x[0]+x[2],.425*rho*x[1]-x[2]};
 hist[n%1200]=soc; if(r==lag || (lag==period && r==0))remote=pending;
 if(!r){
 for(int i=0;i<2;i++){
 double slope=(x[3+i]-x[5+i])/.3;
 if(aw && abs(slope)>=rate && slope*ace[i]<0)o[6]++;
 else j[i]+=T*ace[i];
 u[i]=-kp*ace[i]-ki*j[i];
 }
 double c1=u[0],ref=share*c1;
 double E=ref>=0 ? (soc-.2)*capacity*p[21] : (.8-soc)*capacity/p[21];
 double last=n>=age?hist[(n-age)%1200]:p[17];
 double measured=clamp(last+p[24],.2,.8);
 double margin=p[25] ? abs(p[24])+.1*p[23]/(capacity*p[21]) : 0.;
 double estimate=ref>=0 ? (measured-.2-margin)*capacity*p[21] : (.8-measured-margin)*capacity/p[21];
 double bound=max(0.,(estimate-p[22])/(T+delay));
 pending=p[22]<0 ? ref : clip(ref,min(.1,bound));
 if(p[25]==2){double z=ref>=0?measured:1-measured; double gain=z<=.1?0:z>=.8?1:1/(1+exp(-10*(z-.5)/(z<.5?.4:.3)));pending=ref*gain;}
 if(p[25]==3){double z=ref>=0?measured:1-measured;pending=z<.30?0:ref;}
 if(p[25]==4){double z=ref>=0?measured:1-measured;pending=ref*clamp((z-.2)/.3,0.,1.);}
 u[0]=c1-pending;
 for(int i=0;i<2;i++){o[21+i]+=abs(u[i]-uprev[i]);uprev[i]=u[i];}
 o[15]+=T*abs(pending);o[16]+=T*abs(ref);o[17]=max(o[17],abs(c1-u[0]-pending));
 if(abs(pending-ref)>1e-12)o[18]++;
 if(p[22]>=0)o[19]=max(o[19],abs(pending)*(T+delay)-max(0.,E-p[22]));
 }
 if(n%lround(.1/dt)==0){
 for(int h=3;h>0;h--)history[h]=history[h-1];
 history[0]=x[0];local=-droop*(history[lround(10*p[15])]+p[16]*noise(gen));
 }
 double cap=.1*((t>=45&&t<120)?p[19]:1.);
 double ev=clip(remote+local,cap);
 if(soc<=.2&&ev>0 || soc>=.8&&ev<0)ev=0;

 auto rhs=[&](X z){
 X y{};
 for(int i=0;i<2;i++){
 y[i]=(z[5+i]+(i?z[2]-l2:z[7]-z[2]-l1)-S[i]*z[i]/120)*6/(S[i]*(i?b:a));
 y[3+i]=(u[i]-(z[i]-clip(z[i],db))*S[i]/2.4-z[3+i])/G[i];
 y[5+i]=clip((z[3+i]-z[5+i])/TT[i],S[i]*rate);
 }
 y[2]=2*M_PI*.0866*(z[0]-z[1]);y[7]=(ev-z[7])/te;
 return y;};
 auto A=rhs(x),B=rhs(add(x,A,dt/2)),C=rhs(add(x,B,dt/2)),D=rhs(add(x,C,dt));
 double y0[2]={x[5],x[6]};
 for(int i=0;i<8;i++)x[i]+=dt*(A[i]+2*B[i]+2*C[i]+D[i])/6;
 for(int i=0;i<2;i++){double r=abs(x[5+i]-y0[i])/dt;o[23+i]+=abs(x[5+i]-y0[i]);o[25+i]+=dt*abs(x[5+i]);o[27+i]=max(o[27+i],r);if(r>=S[i]*rate*(1-1e-6))o[29+i]+=dt;if(t>=12)R[i].push_back(r);o[33+i]+=dt*abs(ace[i]);}
 o[12]+=dt*x[7];
 double raw=x[7];
 x[7]=clamp(clip(raw,cap),-(.8-soc)*capacity/(dt*p[21]),(soc-.2)*capacity*p[21]/dt);
 if(abs(raw-x[7])>1e-12)o[9]+=dt;
 soc=clamp(soc-dt*(x[7]>0?x[7]/p[21]:x[7]*p[21])/capacity,.2,.8);
 o[13]+=dt*x[7];o[14]=soc;
 double am=min((soc-.2)*capacity*p[21],(.8-soc)*capacity/p[21]);
 if(am<.075)o[20]+=dt;
 if(am<.050)o[35]+=dt;
 if(am<.100)o[36]+=dt;
 o[37]=min(o[37],am);
 if(tr&&n%lround(.1/dt)==0){int k=n/lround(.1/dt);double v[7]={x[0]*1000,x[1]*1000,remote,x[7],x[5],soc,am};for(int i=0;i<7;i++)tr[7*k+i]=v[i];}
 o[7]=min(o[7],soc);o[8]=max(o[8],soc);
 if(soc<=.20000001||soc>=.79999999)o[10]+=dt;
 if(abs(remote+local)>cap)o[11]+=dt;
 double f=max(abs(x[0]),abs(x[1]))*1000;
 o[0]=max(o[0],f);if(t>=150)o[1]=max(o[1],f);
 o[2]+=dt*(abs(ace[0])+abs(ace[1]));o[3]=max(o[3],abs(x[7]));o[4]+=dt*abs(x[7]);o[5]=max(o[5],abs(x[0])*1000);
 }
 for(int i=0;i<2;i++){size_t k=(size_t)(.95*(R[i].size()-1));nth_element(R[i].begin(),R[i].begin()+k,R[i].end());o[31+i]=R[i][k];}
}
