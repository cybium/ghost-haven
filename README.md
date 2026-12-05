# Blender CI starter

This standalone example renders a procedural cube and sphere. It does not open a scene file, accept external asset input, or use secrets.

Run **Synthetic Blender smoke** from the repository's **Actions** tab on the default branch. The Ubuntu job installs Blender, renders one 192 × 128 frame with Cycles on CPU, and retains only the verified PNG for three days. It does not benchmark rendering or use a GPU.

With Blender already installed, run locally:

```sh
blender --background --factory-startup --disable-autoexec --threads 2 \
  --python-exit-code 1 --python render_smoke.py -- --output smoke.png
```
