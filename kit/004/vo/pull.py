import sys,json,base64,hashlib
f,name,n,h0,h1=sys.argv[1:6]
t=json.load(open(f))[0]['text']
s=t.split('"',1)[1].split('|',1)[0][:int(n)]
hs=''.join(hashlib.sha256(s[i:i+1000].encode()).hexdigest()[:8] for i in range(0,len(s),1000))
ok=hs[:16]==h0 and hs[-16:]==h1
print('hash ok' if ok else 'HASH MISMATCH',len(s))
open(f'/home/claude/work/vo2/fx/{name}.webm','wb').write(base64.b64decode(s))
