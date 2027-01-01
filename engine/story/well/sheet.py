import cv2,sys,numpy as np
fs=sys.argv[2:];O=[cv2.resize(cv2.imread(f),(270,480)) for f in fs]
for o,f in zip(O,fs):cv2.putText(o,f.split('/')[-1][:-4],(5,15),0,.45,(0,255,255),1)
rows=[np.hstack(O[k:k+6]+[np.zeros_like(O[0])]*(6-len(O[k:k+6]))) for k in range(0,len(O),6)]
cv2.imwrite(sys.argv[1],np.vstack(rows))
