import sys,subprocess,cv2,numpy as np
fr=[int(x) for x in sys.argv[1].split(',')]
for i in fr: subprocess.run(['python3','film5.py',str(i),str(i+1),'1','405','720','8','an5'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
cv2.imwrite('p.jpg',np.hstack([cv2.imread(f'an5/{i:04d}.png') for i in fr]),[1,88])
