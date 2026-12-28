import soundfile as sf,json,numpy as np
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=["Halifax, nineteen seventeen. This ship is about to explode.",
"It's packed with explosives, and it's on fire.",
"Vince Coleman works seven hundred and fifty feet away.",
"A sailor warns him. Get out. Now.",
"But a train is coming. Up to three hundred people on board.",

"So he turns around... and goes back.",
"He taps one message. Hold up the train.",
"It races down the line.",
"Station after station switches its signals to stop.",
"Then, his last words. Good-bye, boys.",
"Vince Coleman died at his post.",
"The train lost its windows. Its passengers lived.",
"Historians still argue whether his message stopped it.",
"But the whole line had heard him. Relief trains came that same day.",
"His telegraph key is still in a museum in Halifax.",
"Would you have gone back?"]
D=[]
for i,t in enumerate(L):
    a,sr=k.create(t,voice='bm_george',speed=1.2,lang='en-us'); z=np.where(abs(a)>.01)[0]; a=a[max(0,z[0]-400):z[-1]+1200]; sf.write(f'l{i:02d}.wav',a,sr); D.append(round(len(a)/sr,2))
print(D,sum(D)); json.dump([L,D],open('d.json','w'))
