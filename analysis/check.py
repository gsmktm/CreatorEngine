from movement import *
rng=np.random.default_rng(27)
a=cv.GaussianBlur(rng.integers(0,256,(640,360),dtype=np.uint8),(5,5),1)
assert compare(a,a)['status']=='hold'
assert compare(a*0,a*0+30)['status']=='unknown'
b=cv.warpAffine(a,cv.getRotationMatrix2D((180,320),0,1.012),(360,640))
r=compare(a,b)
assert abs(r['scale']-1.012)<.003 and r['local_fraction']<.02
c=b.copy()
c[180:455,80:280]=b[180:455,75:275]
v=compare(a,c)
assert v['local_fraction']>.06,v
print('Zoom residual',r['local_fraction'],'with moving patch',v['local_fraction'])
