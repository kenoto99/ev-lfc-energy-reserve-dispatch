from run import *
d=pd.read_csv('holdout.csv')
orig=c.CDLL('../P11/plant.so')
orig.sim.restype=None
sample=pd.concat([d[d.delay==d['T']]['case'].drop_duplicates().head(3),d[d.delay<d['T']]['case'].drop_duplicates().head(3)])
assert len(sample)==6
tested=0
for _,r in d[d['case'].isin(sample)].iterrows():
 p=r.loc['kp':'guard'].astype(float).tolist()
 o=(c.c_double*20)()
 orig.sim((c.c_double*26)(*p),o)
 np.testing.assert_allclose(list(o),r.loc['peak':'excess'].astype(float),atol=1e-9,rtol=1e-9)
 tested+=1
print(tested,'scenario-policy rows checked against P11')
