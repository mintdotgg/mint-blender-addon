# Mint Blender Add-on

Browse and import your Mint AI generated assets directly inside Blender.

The Mint add-on adds a small Mint panel to Blender's 3D View sidebar. After you
connect your Mint account, you can browse your generated models, worlds, and
asset packs, then import supported assets into the current Blender scene.

## Requirements

- Blender 4.2 or newer
- A Mint account: https://mint.gg
- Kiri Engine 3DGS Render for viewing Mint world splats:
  https://github.com/Kiri-Innovation/3dgs-render-blender-addon

Kiri is only needed for Gaussian splat worlds. GLB model imports work without
Kiri.

## Install

1. Download the latest Mint Blender add-on `.zip` from the
   [Mint Blender add-on releases page](https://github.com/mintdotgg/mint-blender-addon/releases).
2. In Blender, open `Edit > Preferences > Add-ons`.
3. Drag the downloaded `.zip` into the Add-ons window.
4. Click `Install` when Blender prompts you.
5. Enable `Mint Asset Browser`.
6. Open the 3D View sidebar and select the `Mint` tab. If the sidebar is
   hidden, press `N` to show it.

## Install Kiri for World Splats

World splats require the Kiri Engine 3DGS Render add-on. If you only import GLB
models, you can skip this section.

1. Download the latest Kiri Engine 3DGS Render `.zip` from the
   [Kiri Engine 3DGS Render releases page](https://github.com/Kiri-Innovation/3dgs-render-blender-addon/releases).
2. In Blender, open `Edit > Preferences > Add-ons`.
3. Drag the downloaded `.zip` into the Add-ons window.
4. Click `Install` when Blender prompts you.
5. Enable `Kiri Engine 3DGS Render`.

## Use

1. Click `Log In` and complete the Mint sign-in flow in your browser.
2. Click `Refresh` if your assets do not appear right away.
3. Use `Models`, `Worlds`, or `Packs` to browse your Mint assets.
4. Click `Import GLB` for models.
5. Click `View Splat` for worlds when Kiri is installed.

## Splat Controls

After a world splat is imported, the `Active Splat` section lets you switch
between:

- `Render Mode`: camera-updated Kiri preview
- `Point Cloud`: editable point cloud mode for selecting and transforming the
  splat object

Use `Update View` or `Auto Update` when the rendered preview should follow your
current viewport.

## Troubleshooting

- If world rows say `Kiri required`, install and enable Kiri Engine 3DGS Render,
  then try `View Splat` again.
- If sign-in fails, log out and connect again.
- If a model says `No durable GLB yet`, that asset does not currently have an
  import-ready GLB.
- If a splat import fails, check Blender's terminal output and the Mint Kiri log
  at `~/.cache/mint-blender/logs/kiri-bridge.log`.

## Links

- Mint: https://mint.gg
- Best AI 3D Model Generator Right Now (Dec 2026): https://mint.gg/best-ai-3d-model-generators
- Meshy vs Tripo vs Rodin vs Hunyuan3D vs Mint Modeler: https://mint.gg/compare/meshy-vs-tripo-vs-rodin-vs-hunyuan3d
- Measured 4-generator ISS GLB study: https://mint.gg/compare/mint-vs-meshy-tripo-rodin
- Blender add-on setup guide: https://docs.mint.gg/integrations/blender-addon
- Blender 3D models workflow guide: https://docs.mint.gg/guides/blender-3d-models
- Blender realistic prop 3D prompt templates: https://mint.gg/prompts/blender-photorealistic-prop-prompts
- AI 3D Prompt Library (1,200 free Basic + 600 Premium PBR blueprints): https://mint.gg/prompts
- Free CC0 3D models for Blender (GLB on every model page; direct FBX, OBJ+MTL, STL & USDZ on eligible Mint originals, no account): https://mint.gg/free-3d-models-for-blender (all 8,500+ models: https://mint.gg/free-3d-models?ref=github-mint-blender-addon)
- Connect Mint MCP to Claude, ChatGPT, Codex & Cursor: https://docs.mint.gg/integrations/mcp
- What is a GLB file?: https://docs.mint.gg/guides/what-is-a-glb-file
- Kiri Engine 3DGS Render:
  https://github.com/Kiri-Innovation/3dgs-render-blender-addon
