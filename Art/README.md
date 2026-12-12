# Field reserve case

An original hard-surface prop modeled in Blender 4.5 LTS. It uses custom contour rings and swept profiles: a tapered formed shell, stepped lid, continuous gasket, recessed identification panel, curved carrying handle, safety latches, rear hinge pins, protective seams and inset feet. The medical cross is one outlined mesh. Stencil lettering remains editable in the Blender file.

The source has 23 mesh objects and 1,428 construction vertices before bevel evaluation and lettering conversion. Each mesh has a UV map; the five materials use colors, roughness and metallic values rather than image textures. The nominal case width is 60.5 cm. The GLB keeps a meter-scale root transform, and includes the evaluated edge treatment.

## Files

- `Exports/SupplyWatch_FieldCase.blend`: editable source, materials, lights and camera.
- `Exports/SupplyWatch_FieldCase.glb`: self-contained model for inspection/import.
- `Exports/fieldcase.png`: transparent studio render.
- `Exports/model-report.json`: construction metadata.
- `../Demo/assets/case_00.png` through `case_11.png`: twelve rendered views of this same model.

Rebuild with:

```text
blender --background --factory-startup --python-exit-code 1 --python Art/build_fieldcase.py
```

`Tests/test_art.py` checks the GLB container, embedded buffers, mesh/material complexity, source signature, UV report and turntable files. Game-specific collision meshes, LODs, painted wear textures and a Path of Titans export preset are not included. This prop is used in the demo and mod preview artwork; it is not a new 3D world object in RimWorld.

No downloaded meshes, textures or game assets were used. The asset and generator are MIT licensed, with AI assistance documented alongside the code.
