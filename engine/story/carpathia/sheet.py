import cv2,numpy as np,sys,glob
fs=sys.argv[2:];im=[cv2.imread(f) for f in fs];h=max(i.shape[0] for i in im)
im=[cv2.putText(cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h)),f.split('/')[-1][:7],(5,20),0,.6,(0,255,255),2) for i,f in zip(im,fs)]
rows=[np.hstack(im[k:k+6]+[np.zeros_like(im[0])]*(6-len(im[k:k+6]))) for k in range(0,len(im),6)]
cv2.imwrite(sys.argv[1],np.vstack(rows))
