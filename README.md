# HOLLOW-MARCH-ASSETS

Prop funnel for The Hollow March, reskinned from Gabriel's ACCESS trades
world. Live page is plain; this README carries the working notes.

## Contents

- `index.json` — manifest: every asset's slug, kit, file, bytes, triangles,
  bounding box (metres), material → surface mapping, source repo/path/blob
  SHA, and LOD note.
- `models/*.glb` — binary glTF, metres, +Y up. `-lod1.glb` companions exist
  for the heaviest models (vertex-clustered).
- `tools/` — the converter (`convert.py`, OBJ → reskinned GLB),
  `reskin_glb.py` (material reskin for source GLBs), and `selection.json`.
- `docs/inventory.md` — full inventory of the source repos and what was
  left behind, with reasons.
- `docs/proof.png` — flat-shaded proof render of a sample.

## Reskin

Source models use one shared flat PBR material library (`slipcurve.mtl`,
128 materials) and carry no UVs. Conversion therefore:

1. Remaps each source material to a HOLLOW-MARCH-TEXTURES surface
   (brick, moss_stone, moss_timber, rust_metal, metal_siding, worn_stone,
   concrete, bark, forest_floor, dirt, gravel_road, thatch, …), recorded in
   the GLB material's `extras.surface` and in `index.json`.
2. Generates box-projected `TEXCOORD_0` at that surface's tiling scale, so
   the textures funnel's diff/nor/rough/ao maps can be applied at load.
3. Bakes a kit palette into `baseColorFactor` / roughness / metallic /
   emissive so models read correctly even untextured:
   - `ruined-stone-wood` — desaturated, darkened, roughness up.
   - `rusty-steampunk` — hues pulled to rust, saturation capped.
   - `demonic-cyberpunk` — dark violet shift, metalness up, lamp/LED/glass
     materials emissive violet.

Textures are not duplicated here; they stay in HOLLOW-MARCH-TEXTURES.

## Loading (Three.js sketch)

```js
const index = await (await fetch('https://gostrogis.github.io/HOLLOW-MARCH-ASSETS/index.json')).json();
const texIndex = await (await fetch('https://gostrogis.github.io/HOLLOW-MARCH-TEXTURES/index.json')).json();
// GLTFLoader + MeshoptDecoder (the ACCESS_IS4S-sourced GLBs use
// EXT_meshopt_compression; the OBJ-sourced ones need no decoder).
// After load, walk materials: material.userData / extras.surface names the
// texture surface to apply, or leave the baked palette as-is.
```

## Provenance

Geometry is Gabriel's own ACCESS trades catalogue (private
`access-trades-world`, plus six GLBs from public `ACCESS_IS4S`). No LFS
pointers were involved: neither repo uses Git LFS for these files, and every
fetched blob was verified as real content (OBJ header / `glTF` magic) at the
exact tree size before conversion. Per-asset source path and blob SHA are in
`index.json`.
