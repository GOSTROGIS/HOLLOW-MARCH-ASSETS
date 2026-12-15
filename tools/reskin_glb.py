import json,struct,os
src=open(os.path.expanduser('~/workspace/hm-assets-work/convert.py')).read().split('jobs=')[0]
exec(src)
WORK=os.path.expanduser('~/workspace/hm-assets-work'); OUT=os.path.expanduser('~/workspace/hm-assets-repo')
jobs=json.load(open(f'{WORK}/is4s_jobs.json')); assets=[]
for name,path,sha,size in jobs:
 slug=name if name!='propane-tank-1000' else 'propane-tank-1000-is4s'
 data=open(f'{WORK}/src/is4s__{name}.glb','rb').read()
 ln,typ=struct.unpack('<I4s',data[12:20]); gltf=json.loads(data[20:20+ln]); rest=data[20+ln:]
 mats=[]
 for m in gltf.get('materials',[]):
  nm, surf = reskin(m.get('name','default'),'rusty-steampunk'); mats.append(nm)
 gltf['materials']=mats
 # drop material extensions that may conflict
 for k in ('extensionsUsed','extensionsRequired'):
  if k in gltf: gltf[k]=[e for e in gltf[k] if not e.startswith('KHR_materials')]
  if k in gltf and not gltf[k]: del gltf[k]
 js=json.dumps(gltf,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
 glb=b'glTF'+struct.pack('<II',2,12+8+len(js)+len(rest))+struct.pack('<I4s',len(js),b'JSON')+js+rest
 open(f'{OUT}/models/{slug}.glb','wb').write(glb)
 # triangles from accessors
 tris=0
 for mesh in gltf.get('meshes',[]):
  for prim in mesh['primitives']:
   acc=gltf['accessors'][prim.get('indices',prim['attributes']['POSITION'])]; tris+=acc['count']//3
 assets.append({"slug":slug,"kit":"rusty-steampunk","file":f"models/{slug}.glb","bytes":len(glb),"triangles":tris,
  "materials":[{"source":m["extras"]["sourceMaterial"],"surface":m["extras"]["surface"]} for m in mats],
  "source":{"repo":"GOSTROGIS/ACCESS_IS4S","path":path,"blobSha":sha,"bytes":size,"format":"GLB (materials reskinned in place; geometry untouched, no UVs in source)"},
  "lodNote":"single LOD; cull beyond ~180 m"})
 print(slug,tris,len(glb))
json.dump(assets,open(f'{WORK}/assets_is4s.json','w'),indent=1)
