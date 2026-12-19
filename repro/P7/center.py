from run import *
z=[(*r[:11],.5,*r[12:]) for r in cases(598062,200)]
assert all(x[11]==.5 for x in z)
d=run({str(s):(.01,.025,s,.125) for s in [0,.15,.5]},z,.005,.95)
d.to_csv('center.csv',index=False)
a=d.pivot(index='case',columns='share',values='peak')
print(a.mean(),(a[.15]-a[0]).mean(),(a[.5]-a[0]).mean(),d.at_limit_s.max())
