from run import *
z=cases(598080,200)
g={'sigmoid':(.01,.025,.5,.125,-1,0,0,2),'sigmoid_plus':(.01,.025,.5,.125,-1,2,.005,2),'sigmoid_minus':(.01,.025,.5,.125,-1,2,-.005,2)}
d=run(g,z,.005,.95)
d.to_csv('comparators.csv',index=False)
print(d.groupby('model').agg(peak=('peak','mean'),iae=('iae','mean'),energy=('effort','mean'),hits=('at_limit_s',lambda x:sum(x>0)),ret=('scheduled','sum'),req=('requested','sum')))
