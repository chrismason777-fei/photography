# Assets and redistribution

| Bundled asset | Origin and rights | Treatment |
|---|---|---|
| `src/assets/bust.glb` | MakeHuman core `makehuman/data/3dobjs/base.obj` and `makehuman/data/targets/macrodetails/asian-female-young.target`, both under CC0 1.0 per sections C and D of the upstream licence and embedded asset notices. [Pinned licence](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md) · [Base mesh](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj) · [Morph](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/targets/macrodetails/asian-female-young.target) | Morph applied to body surface, cropped to bust, subdivided once and exported using Blender 4.3.2. The CC0 text accompanies the GLB. The upstream modifier is named “young” and is the adult macro preset, distinct from its separately labelled baby and child presets. The result is a fictional geometry study. |
| Three.js 0.183.2 and imported addons | MIT. The package licence accompanies the distributed modules. [Three.js licence](https://github.com/mrdoob/three.js/blob/r183/LICENSE) | Browser ESM files from the pinned npm package. |
| Eyes, plain skin material, floor, background, modifier, controls and experimental code | Implemented in this experiment | No outside texture, likeness, reference photo or proprietary simulator asset. |
| Report captures | Rendered by the experiment from the assets above | Separate from the deployment ZIP. |

The MakeHuman application source uses AGPL. The deployment bundles a derivative of the separately licensed core graphical assets and the CC0 text. Blender is a conversion tool. No MakeHuman or Blender program is bundled.

A future model's skin, eyebrows, hair, eye textures and wardrobe need their own documented licences. Approval to render an image or use a model in a desktop tool is insufficient to distribute the original or converted mesh through a public web application.

## Phase 0.1 additions

`src/assets/brown-eye.png` is the exact MakeHuman core file `makehuman/data/eyes/materials/brown_eye.png` at revision a8bc2d54ff0ac92e78ff71431b1023eda42bf482. The same pinned project's asset CC0 declaration covers this graphical asset. The renderer samples its iris region through UV coordinates and adds light-dependent highlights with the material. The original texture file is unchanged. Skin roughness/micro-bump numerical data and the neutral torso colour region are authored here. No new human mesh, hair, brow or lash accessory was acquired. [Pinned eye texture](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/eyes/materials/brown_eye.png)

## Phase 0.2 additions

Mode/recipe interfaces, positional pad drawings, inspection-only body/stool/stand primitives and background exercises are authored in this experiment. No new third-party human asset, photograph, texture or external runtime dependency was added. Recipe previews are actual rendered captures; user photographs are local IndexedDB data and appear only in explicit personal exports, never in the deployment ZIP. Comparison captures use the same licensed model and local materials above.
