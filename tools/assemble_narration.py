import json, os, math, re, wave, subprocess
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
T=json.load(open('timeline.json')); V=json.load(open('voice_manifest.json')); starts=T['starts']; total=T['duration']
assert set(starts)==set(V),(set(starts)-set(V),set(V)-set(starts))
Path('norm').mkdir(exist_ok=True)
def normalize(k):
    item=V[k]; p=item['path']; out=f'norm/{k}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-af','loudnorm=I=-19:TP=-1.5:LRA=8:linear=false','-ar','48000','-c:a','pcm_s16le',out],check=True)
    with wave.open(out) as w:
        assert w.getframerate()==48000 and w.getnchannels()==1
        samples=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
        duration=len(samples)/48000
    env=np.sqrt(np.mean(samples[:len(samples)//4800*4800].reshape(-1,4800)**2,axis=1))
    active=np.where(env>0.008)[0]
    assert active.size, k
    print(k,round(duration,2),'RMS',round(20*np.log10(np.sqrt(np.mean(samples**2))),1),'peak',round(20*np.log10(np.max(np.abs(samples))),1),'active',round(active[0]/10,1),round(active[-1]/10,1),flush=True)
    assert abs(duration-item['duration'])<0.2
    return k,out
with ThreadPoolExecutor(max_workers=4) as ex: normalized=dict(ex.map(normalize,V.keys()))
# Assemble only existing generated speech and interspersed silence for independent thinking.
rate=48000
with wave.open('voice_timeline.wav','wb') as dest:
    dest.setparams((1,2,rate,0,'NONE','not compressed'))
    pos=0
    for k,start in sorted(starts.items(),key=lambda kv:kv[1]):
        samples=int(round(start*rate));assert samples>=pos,(k,samples,pos)
        dest.writeframes(b'\0\0'*(samples-pos))
        with wave.open(normalized[k],'rb') as w:
            raw=w.readframes(w.getnframes());dest.writeframes(raw);pos=samples+len(raw)//2
    assert pos<=total*rate
    dest.writeframes(b'\0\0'*(total*rate-pos))
# Optional captions: split exact narration into approximate timed sentence chunks.
def ts(s):
    m=int(round(s*1000)); h=m//3600000;m%=3600000;minute=m//60000;m%=60000;sec=m//1000;ms=m%1000
    return f'{h:02d}:{minute:02d}:{sec:02d},{ms:03d}'
sub=[]
for k,start in sorted(starts.items(),key=lambda kv:kv[1]):
    item=V[k];script=item['script'];duration=item['duration'];sentences=re.split(r'(?<=[.!?]) +',script)
    chunks=[]
    for sent in sentences:
        # wrap long sentences into moderately-sized phrases
        words=sent.split(); chunk=[]
        for word in words:
            if len(' '.join(chunk+[word]))>65 and chunk:
                chunks.append(' '.join(chunk));chunk=[]
            chunk.append(word)
        if chunk:chunks.append(' '.join(chunk))
    weights=[len(x.split())+0.6 for x in chunks];start+=0.5;available=duration-1.2;position=start
    for text,weight in zip(chunks,weights):
        end=position+available*weight/sum(weights)
        sub.append((position,end,text));position=end
with open('voice_captions.srt','w') as f:
    for n,(a,b,s) in enumerate(sub,1):f.write(f'{n}\n{ts(a)} --> {ts(b)}\n{s}\n\n')
chs=[(0,'Welcome'),(20,'The multiplication principle'),(52,'Permutations: order matters'),(84,'Factorials'),(113,'Partial permutations'),(144,'Combinations: order does not matter'),(176,'Remove duplicate teams'),(205,'Choosing three and formulas'),(240,'Repetition allowed or not'),(272,'Identical objects'),(304,'Block method'),(337,'Not together: subtract from the total'),(355,'Recap'),(379,'Practice challenge')]
chs += [(starts['answer'+str(i)]-20,'Practice question '+str(i)) for i in range(1,11)]
chs += [(starts['finish'],'Review and closing')]
with open('chapters.txt','w') as f:
    f.write(';FFMETADATA1\ntitle=The Magic of Counting\nartist=Counting Club\n')
    for i,(t,title) in enumerate(chs):
        end=chs[i+1][0] if i+1<len(chs) else total
        f.write(f'\n[CHAPTER]\nTIMEBASE=1/1000\nSTART={t*1000}\nEND={end*1000}\ntitle={title}\n')
print('Audio and captions ready:',total,'seconds.')
