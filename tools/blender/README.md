# Blender Tools for Region of Waterloo Drinking-Water SCADA Trainer

This directory contains Blender scripts for generating 3D models used in the water treatment training game.

## Setup

Before running any generator scripts, ensure you have the following in your Python code:

```python
import bpy
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as L
```

## Available Generators

### Well Head Generator
```bash
blender -b -P tools/blender/build_well_head.py -- --out data/models/well_head.glb --preview data/models/previews/well_head.png
```

### Treatment Plant Generator
```bash
blender -b -P tools/blender/build_treatment_plant.py -- --out data/models/treatment_plant.glb --preview data/models/previews/treatment_plant.png
```

### Storage Tank Generator
```bash
blender -b -P tools/blender/build_storage_tank.py -- --out data/models/storage_tank.glb --preview data/models/previews/storage_tank.png
```

## Notes

- All models use Blender 4.x headless Python API
- 1 Blender unit = 1 meter, Z-up in Blender, exports as glTF binary Y-up
- Origins are placed at ground level in the center of each site
- Models are generic and unbranded (no logos, company names, or trademarks)
- Dimensions are based on public sources; estimated values are marked with `# ESTIMATE`
- Triangle counts are printed during generation
- Keep models light enough for smooth browser rendering
