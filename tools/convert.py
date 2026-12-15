import json,os,struct,math,colorsys,re
WORK=os.path.expanduser('~/workspace/hm-assets-work'); OUT=os.path.expanduser('~/workspace/hm-assets-repo')
# MTL
mtl={}; cur=None
for line in open(f'{WORK}/slipcurve.mtl'):
 p=line.split()
 if not p: continue
 if p[0]=='newmtl': cur=p[1]; mtl[cur]={}
 elif cur and p[0] in ('Kd','Pr','Pm'): mtl[cur][p[0]]=[float(x) for x in p[1:]]
# textures surfaces tiling
tex=json.load(open(os.path.expanduser('~/workspace/hm-textures-repo/index.json')))
tiling={s['name']:s.get('tilingMetres',2.0) for s in tex['surfaces']}

def surface_for(m,kit):
 m=m.lower()
 if m.startswith('brick'): return 'kiln_black_brick' if kit=='demonic-cyberpunk' else ('ember_brick' if kit=='rusty-steampunk' else 'brick')
 if m in ('granite','stone'): return 'moss_stone' if kit=='ruined-stone-wood' else 'worn_stone'
 if m.startswith('concrete'): return 'concrete'
 if m.startswith('timber') or m in ('bench-timber','ply'): return 'moss_timber' if kit=='ruined-stone-wood' else 'timber_planks'
 if m=='bark': return 'bark'
 if m.startswith('foliage') or m in ('plant-green',): return 'forest_floor'
 if m in ('grass','ground','mulch','spoil'): return 'dirt'
 if m=='gravel': return 'gravel_road'
 if m=='sand': return 'sand'
 if m=='asphalt': return 'gravel_road'
 if m in ('brass','bronze','copper'): return 'rust_metal'
 if any(k in m for k in ('steel','iron','galvanised','aluminium','chrome','stainless','grating','mesh','track-steel','wear-steel','cast')): return 'rust_metal' if kit!='demonic-cyberpunk' else 'metal_siding'
 if m.startswith(('container','plant-','paint-','car-','cab-','powder-','cladding')): return 'rust_metal' if kit=='rusty-steampunk' else 'metal_siding'
 if m=='stucco': return 'slate_blue_plaster' if kit=='demonic-cyberpunk' else 'plaster'
 if m.startswith(('canvas','awning','tarp')): return 'linen_plaster'
 if m.startswith('glass') or m=='mirror' or m=='water': return None
 if m.startswith(('lamp-','led','sign-','reflective','signal')): return None
 if m in ('checker','chevron','hazard-yellow','hi-vis','hi-vis-yellow','hardhat','hardhat-yellow'): return 'rust_metal'
 if m=='rubber' or m.startswith('rubber'): return 'dirt'
 if m=='rope': return 'thatch'
 if m=='netting': return 'thatch'
 return 'worn_stone'

def srgb2lin(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def reskin(m,kit):
 base=mtl.get(m,{}); kd=base.get('Kd',[0.5,0.5,0.5]); rough=base.get('Pr',[0.9])[0]; metal=base.get('Pm',[0])[0]
 h,s,v=colorsys.rgb_to_hsv(*kd)
 emissive=None
 if kit=='ruined-stone-wood':
   s*=0.55; v*=0.72; rough=min(1,rough+0.12); metal*=0.5
   if m.startswith('foliage'): h,s,v=0.29,0.45,v*0.8
 elif kit=='rusty-steampunk':
   # pull hue toward rust, keep some variation
   if s>0.08: h=h*0.35+0.06*0.65
   s=min(0.5,s*0.8+0.1); v*=0.52; rough=min(1,rough+0.18); metal=min(0.85,metal+0.15) if metal>0.2 else metal
 elif kit=='demonic-cyberpunk':
   if m.startswith(('lamp-','led','sign-','reflective')) or m in ('glass','glass-dark','mirror'):
     h,s,v=0.78,0.85,0.55; emissive=[0.35,0.05,0.55]
   else:
     h=h*0.4+0.75*0.6 if s>0.1 else h; s=min(0.55,s+0.08); v*=0.38; rough=max(0.25,rough-0.15); metal=min(0.9,metal+0.25)
 if kit!='demonic-cyberpunk' and m.startswith('lamp-'):
   emissive=[0.45,0.25,0.06]
 rgb=colorsys.hsv_to_rgb(h%1,max(0,min(1,s)),max(0,min(1,v)))
 surf=surface_for(m,kit)
 mat={"name":f"{surf or 'untextured'}:{m}","doubleSided":True,
      "pbrMetallicRoughness":{"baseColorFactor":[round(srgb2lin(c),4) for c in rgb]+[1],
      "roughnessFactor":round(max(0.05,min(1,rough)),3),"metallicFactor":round(max(0,min(1,metal)),3)},
      "extras":{"sourceMaterial":m,"surface":surf,"kit":kit}}
 if emissive: mat["emissiveFactor"]=emissive
 return mat,surf

def parse_obj(path):
 verts=[]; norms=[]; faces={}  # mat -> list of tris [(vi,ni)*3]
 cur='default'
 for line in open(path):
  if line.startswith('v '): verts.append(tuple(float(x) for x in line.split()[1:4]))
  elif line.startswith('vn '): norms.append(tuple(float(x) for x in line.split()[1:4]))
  elif line.startswith('usemtl '): cur=line.split()[1]
  elif line.startswith('f '):
   pts=[]
   for tok in line.split()[1:]:
    a=tok.split('/'); vi=int(a[0])-1; ni=int(a[2])-1 if len(a)>2 and a[2] else -1
    pts.append((vi,ni))
   for i in range(1,len(pts)-1): faces.setdefault(cur,[]).append((pts[0],pts[i],pts[i+1]))
 return verts,norms,faces

def build_glb(slug,kit,verts,norms,faces,quant=None):
 # quant: grid size for LOD clustering (snap positions)
 materials=[]; mat_idx={}; primitives=[]; bin_chunks=[]; buffer_views=[]; accessors=[]
 offset=0
 def add_buffer(data,target=None):
  nonlocal offset
  pad=(4-len(data)%4)%4; data=data+ b'\x00'*pad
  bv={"buffer":0,"byteOffset":offset,"byteLength":len(data)-pad}
  if target: bv["target"]=target
  buffer_views.append(bv); bin_chunks.append(data); offset+=len(data); return len(buffer_views)-1
 total_tris=0; allpos=[]
 for mat_name,tris in faces.items():
  if mat_name not in mat_idx:
   m,surf=reskin(mat_name,kit); materials.append(m); mat_idx[mat_name]=len(materials)-1
  else: surf=materials[mat_idx[mat_name]]["extras"]["surface"]
  tile=tiling.get(surf,2.0) if surf else 2.0
  vmap={}; pos=[]; nor=[]; uv=[]; idx=[]
  for tri in tris:
   # flat normal fallback / degenerate check after quant
   ids=[]
   for vi,ni in tri:
    p=verts[vi]
    if quant: p=tuple(round(c/quant)*quant for c in p)
    n=norms[ni] if 0<=ni<len(norms) else (0,1,0)
    ax=max(range(3),key=lambda i:abs(n[i]))
    others=[i for i in range(3) if i!=ax]
    u=(p[others[0]]/tile, p[others[1]]/tile)
    key=(p,) if quant else (p,n,tuple(round(x,4) for x in u))
    if key not in vmap:
     vmap[key]=len(pos); pos.append(p); nor.append(n); uv.append(u)
    ids.append(vmap[key])
   if len(set(ids))<3: continue
   # skip degenerate area
   a,b,c=[pos[i] for i in ids]
   ux,uy,uz=b[0]-a[0],b[1]-a[1],b[2]-a[2]; vx,vy,vz=c[0]-a[0],c[1]-a[1],c[2]-a[2]
   cx,cy,cz=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx
   if cx*cx+cy*cy+cz*cz<1e-12: continue
   idx.extend(ids)
  if not idx: continue
  total_tris+=len(idx)//3; allpos.extend(pos)
  def accessor(data,comp,typ,count,mn=None,mx=None):
   bv=add_buffer(data,34962 if typ!='SCALAR' else 34963)
   acc={"bufferView":bv,"componentType":comp,"count":count,"type":typ}
   if mn is not None: acc["min"]=mn; acc["max"]=mx
   accessors.append(acc); return len(accessors)-1
  flat=[c for p in pos for c in p]
  mn=[min(p[i] for p in pos) for i in range(3)]; mx=[max(p[i] for p in pos) for i in range(3)]
  pa=accessor(struct.pack('<%df'%len(flat),*flat),5126,'VEC3',len(pos),mn,mx)
  na=accessor(struct.pack('<%df'%(len(nor)*3),*[c for n in nor for c in n]),5126,'VEC3',len(nor))
  ua=accessor(struct.pack('<%df'%(len(uv)*2),*[c for u in uv for c in u]),5126,'VEC2',len(uv))
  if len(pos)>65535: ia=accessor(struct.pack('<%dI'%len(idx),*idx),5125,'SCALAR',len(idx))
  else: ia=accessor(struct.pack('<%dH'%len(idx),*idx),5123,'SCALAR',len(idx))
  primitives.append({"attributes":{"POSITION":pa,"NORMAL":na,"TEXCOORD_0":ua},"indices":ia,"material":mat_idx[mat_name]})
 gltf={"asset":{"version":"2.0","generator":"Hollow March assets funnel"},
  "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"name":slug,"mesh":0}],
  "meshes":[{"name":slug,"primitives":primitives}],"materials":materials,
  "accessors":accessors,"bufferViews":buffer_views,"buffers":[{"byteLength":offset}]}
 js=json.dumps(gltf,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
 binb=b''.join(bin_chunks)
 glb=b'glTF'+struct.pack('<II',2,12+8+len(js)+8+len(binb))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(binb),b'BIN\x00')+binb
 bbox=None
 if allpos: bbox={"min":[round(min(p[i] for p in allpos),3) for i in range(3)],"max":[round(max(p[i] for p in allpos),3) for i in range(3)]}
 return glb,total_tris,bbox,materials

jobs=json.load(open(f'{WORK}/jobs.json')); assets=[]
os.makedirs(f'{OUT}/models',exist_ok=True)
for kit,it,sha,size,path in jobs:
 slug=it.split('/')[-1]
 verts,norms,faces=parse_obj(f"{WORK}/src/{it.replace('/','__')}.obj")
 glb,tris,bbox,mats=build_glb(slug,kit,verts,norms,faces)
 open(f'{OUT}/models/{slug}.glb','wb').write(glb)
 entry={"slug":slug,"kit":kit,"file":f"models/{slug}.glb","bytes":len(glb),"triangles":tris,"bboxMetres":bbox,
  "materials":[{"source":m["extras"]["sourceMaterial"],"surface":m["extras"]["surface"]} for m in mats],
  "source":{"repo":"GOSTROGIS/access-trades-world","path":path,"blobSha":sha,"bytes":size,"format":"OBJ (metres, Y-up, no UVs; box-projected UVs generated)"}}
 # LOD1 for heavy models via vertex clustering
 if tris>=6000 and bbox:
  diag=math.dist(bbox["min"],bbox["max"]); q=min(0.12,max(0.04,diag/160))
  g2,t2,_,_=build_glb(slug,kit,verts,norms,faces,quant=q)
  if t2<tris*0.85:
   open(f'{OUT}/models/{slug}-lod1.glb','wb').write(g2)
   entry["lod1"]={"file":f"models/{slug}-lod1.glb","bytes":len(g2),"triangles":t2,"method":f"vertex clustering {q:.3f} m grid"}
 entry["lodNote"]="lod1 beyond ~60 m, impostor/cull beyond ~180 m" if "lod1" in entry else "single LOD; cull beyond ~180 m"
 assets.append(entry); print(slug,kit,tris,len(glb),entry.get('lod1',{}).get('triangles',''))
json.dump(assets,open(f'{WORK}/assets_obj.json','w'),indent=1)
print('total',len(assets),'glb MB',round(sum(a['bytes']+a.get('lod1',{}).get('bytes',0) for a in assets)/1e6,2))
