# ACCESS trades asset inventory (2026-12-15)

Source repos found under GOSTROGIS (gh CLI, tree API; nothing cloned whole):

| Repo | Visibility | Repo size | Tree blobs | Tree bytes | Notes |
|---|---|---|---|---|---|
| access-trades-world | private | 5,767,320 KB | 20,914 | 6,831.7 MB | Unity Metro Vancouver trades world |
| ACCESS_IS4S | public | 2,227,194 KB | 40,174 | 1,671.8 MB | Numeracy hub; mostly Storytold source + textbooks |
| ACCESS_CARTOGRAPHY | private | 82,148 KB | 182 | 147.8 MB | Maps/data, no models |
| SVG_FUNNEL | public | 110,249 KB | 4,171 | 118.3 MB | 2,853 SVG + 1,180 WebP (JZ palette art), no models |
| metro-business-brands | public | 3 KB | 4 | ~0 | Stub; the brand library itself lives in access-trades-world `brands/` |

No Git LFS: access-trades-world has no `.gitattributes` at all; the
`.gitattributes` files in ACCESS_IS4S / SVG_FUNNEL set text/binary handling
only. Blob sizes in the trees are real content sizes. Spot-fetched blobs
matched tree sizes exactly and carried real headers, so no
media.githubusercontent.com LFS route was needed.

## access-trades-world breakdown

- `Assets/ACCESS/Slipcurve/Models/` — **1,479 OBJ models, 707.6 MB, 87
  categories** (tempworks, trees, signs, earthmoving, trucks, cranes,
  buildings, MEP, rail, marine, waste, …), one shared `slipcurve.mtl`
  (128 flat PBR materials, identical blob in every category), metres,
  Y-up, normals, **no UVs**. This is the asset goldmine.
- `Assets/ACCESS/Resources/People/` — 83 FBX (241.7 MB: people + animation
  clips) and 72 PNG (186.7 MB). Left behind: generic people do not belong
  in the March, and FBX needs a heavier conversion path.
- `brands/` — 12,244 files, 5,062.7 MB, of which 3,300 PNG advertising /
  signage artwork = 5,050.8 MB. Left behind: real business branding.
- `Assets/StreamingAssets/World/MetroVancouver/` — 66 `.mvwpack` + canopy /
  horizon packs, 234.1 MB of custom world-pack format. Left behind:
  proprietary pack format, real-place geometry.
- `Assets/StreamingAssets/Kitchen/3d` — 68 `.bin` + 139 PNG (43.9 MB) food
  models with albedo/normal maps; `Shop/3d` — 57 `.bin` + 151 PNG (16.8 MB)
  auto-parts models. Left behind for now: custom `.bin` geometry format
  needs reverse-engineering; food/auto-parts fit is weak. Worth a second
  pass only if a kitchen/forge interior needs them.
- `Assets/ACCESS/Resources/BCBC-Part9/` — 1,844 PNG building-code sprites
  (58.9 MB). Left behind: code diagrams, not props.
- 4 Unity scenes (`.unity`, 0.2 MB) + URP settings. Left behind: Unity-only.
- Branding published PNGs (117.2 MB), scripts (235 C#), docs.

## ACCESS_IS4S breakdown (model-relevant)

- `programs/asphalt-paving/curriculum/work-site-3d/models/` — **46 GLB,
  ~3.1 MB**, same material names as the OBJ catalogue, meshopt-compressed
  (`EXT_meshopt_compression`), no UVs. Six reskinned into this funnel;
  the rest are vehicles/people/cones.
- 550 `.sbs` Substance files (85.9 MB), 2,466 SVG, 762 PNG, 428 JPG,
  156 PDF textbooks (332.3 MB), 63 WAV. Left behind: curriculum material,
  not world props.

## What was grabbed

99 OBJ models (11.58 MB source) chosen for March fit — ruined
stone/wood (church, barn, house shell, bandstand, footbridge, benches,
conifers/oak/hawthorn/willow, ornamental fence, boulders…), rusty
steampunk (stack, silo, boiler, locomotive + wagons, workboat, container,
scaffold, tunnel ring, pipes…), demonic cyberpunk (switchgear,
transformers, cooling tower, digital sign/billboard, data hall…) — plus
6 ACCESS_IS4S GLBs (asphalt plant, crusher cone, jersey barrier, propane
tank, two stockpiles). Modern vehicles, people, branded signage, and
generic street clutter were deliberately excluded.

Result: 105 assets, 110 GLB files (5 LOD1 companions), 7.71 MB total.
Heaviest single file is the meshopt asphalt plant (535 KB, 69,652 tris —
use at distance or cull early). OBJ-sourced models range 12–18,596 tris.

## Reskin plan for the rest of the catalogue

The converter is category-agnostic: any of the remaining ~1,380 OBJ models
can be added by listing it in `tools/selection.json` under a kit and
re-running. Material → surface mapping already covers all 128 catalogue
materials. Sensible next batches if wanted: `trees2/trees3` (88 more
trees), `cpark/cfurn` remainder, `div03` formwork/precast as ruin rubble,
`cranes2`/`process2` as steampunk set pieces (watch triangle counts —
some source OBJs are 5–52 MB and need decimation before conversion).
