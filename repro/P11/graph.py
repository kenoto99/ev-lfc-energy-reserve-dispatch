import pandas as pd,numpy as np,matplotlib.pyplot as p
d=pd.read_csv('policies.csv',index_col=0)
fig,ax=p.subplots(1,3,figsize=(7.1,2.65),layout='constrained')
labels=['0 / −0.5','0 / +0.5','2 / 0','2 / −0.5','2 / +0.5']
for a,col,title in zip(ax,['viol','hits','ret'],['Budget violations','SOC limit encounters','Orders retained (%)']):
 for j,clr,lab in [(0,'#b64a21','Direct'),(1,'#00706d','Guarded')]:
  y=d.loc[[s+str(j) for s in ['a0b-0.005g','a0b0.005g','a2b0g','a2b-0.005g','a2b0.005g']],col].values*(100 if col=='ret' else 1)
  a.barh(np.arange(5)+.36*(j-.5),y,height=.34,color=clr,label=lab)
  for i,v in enumerate(y):a.text(v+.5,i+.36*(j-.5),f'{v:.1f}' if col=='ret' else str(int(v)),va='center',fontsize=6)
 a.set_yticks(range(5),labels if a==ax[0] else []);a.invert_yaxis();a.set_title(title,fontsize=8);a.tick_params(labelsize=7);a.spines[['top','right']].set_visible(False);a.set_xlim(0,max(1,a.get_xlim()[1])*1.13)
ax[0].set_ylabel('Age (s) / bias (pp)',fontsize=7);ax[1].legend(fontsize=7,loc='upper right',frameon=False,bbox_to_anchor=(1.02,-.08),ncol=2)
p.savefig('../../telemetry.pdf')
