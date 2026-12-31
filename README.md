# Mint Blender Add-on

Search and import 8,529 free CC0 Mint original 3D models (9,659 total on mint.gg
including 722 external CC0 GLB imports), and your own Mint AI generated
assets, directly inside Blender.

The Mint add-on adds a small Mint panel to Blender's 3D View sidebar:

- **Free CC0 Library** (no account): search Mint's free CC0 1.0 model library
  by name, category or style, for example `realistic car`, `oak tree` or
  `office chair`, and click `Import GLB`. Free for any use, including
  commercial projects, with no attribution required.
- **My Mint Assets** (Mint account): browse your generated models, worlds, and
  asset packs, then import supported assets into the current Blender scene.

## Requirements

- Blender 4.2 or newer
- Optional Mint account (required only for **My Mint Assets** or paid Credits AI generation — Low builds use up to 2,000 Credits; one-time [Credit Packs from $5](https://mint.gg/packs) for 5,000 non-expiring Credits, or [Explorer plans ($20/mo or less, 24,000 Credits/mo)](https://mint.gg/pricing); the **Free CC0 Library** needs no account): https://mint.gg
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

## Use the Free CC0 Library

1. Open the `Free CC0 Library` section of the Mint panel.
2. Type what you need, for example `realistic car`, and press Enter or click
   `Search`. The first search downloads the free catalog (about 8.5 MB); later
   searches are instant and work offline for a day.
3. Click `Import GLB` on a result. The model is downloaded once and cached.
4. Use the link button next to a model to open its page on mint.gg for more
   formats and details.

## Search the Free CC0 Library from an AI Assistant

If you also use Claude, Cursor, VS Code, or Codex alongside Blender (or pair with Blender MCP), you can search a subset of Mint’s CC0 library without a Mint account by [connecting Mint’s free library MCP](https://mcp.mint.gg/?utm_source=github.com&utm_medium=readme&utm_campaign=blender_addon_mcp#free-library).

> Find three free CC0 wooden chairs in Mint's free library. Preview the one with the fewest triangles and give me its GLB download link. Use existing models only.

For direct MCP setup, use Streamable HTTP (`POST`) at `https://mcp.mint.gg/mcp/library`. Call `search_free_3d_models` with `{"query":"wooden chair","limit":3}`, then pass a returned `slug` to `show_free_3d_model` (`related` results are alternatives). Or add in Claude (choose **Continue → Sign in now / Register automatically → Add → Connect**): [Mint Free 3D Models](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mint%20Free%203D%20Models&connectorUrl=https%3A%2F%2Fmcp.mint.gg%2Fmcp%2Flibrary) (no account) · [Mint 3D Print Maker](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mint%203D%20Print%20Maker&connectorUrl=https%3A%2F%2Fmcp.mint.gg%2Fmcp%2Fprint) (`https://mcp.mint.gg/mcp/print`, 222 kinds of parametric STL/3MF parts, no account) · [Full Mint MCP](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mint&connectorUrl=https%3A%2F%2Fmcp.mint.gg%2Fmcp). Or add in Cursor: [Mint Free 3D Models](https://cursor.com/link/mcp/install?name=mint-library&config=eyJ1cmwiOiJodHRwczovL21jcC5taW50LmdnL21jcC9saWJyYXJ5In0%3D) (no account) · [Mint 3D Print Maker](https://cursor.com/link/mcp/install?name=mint-print&config=eyJ1cmwiOiJodHRwczovL21jcC5taW50LmdnL21jcC9wcmludCJ9) (no account) · [Full Mint MCP](https://cursor.com/link/mcp/install?name=mint&config=eyJ1cmwiOiJodHRwczovL21jcC5taW50LmdnL21jcCJ9). On `https://mcp.mint.gg/mcp`, `search_free_3d_models`, `show_free_3d_model`, and `make_simple_3d_model` cost 0 Credits; custom AI 3D generation requires a Mint account and paid Credits.

## Use Your Mint Assets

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
- Credit Packs & Plans: [One-time Credit Packs from $5](https://mint.gg/packs) (5,000 Credits, never expire, no subscription) · [Compare plans](https://mint.gg/pricing) (Explorer plans $20/mo or less, 24,000 Credits/mo)
- CC0 3D Model Packs & Asset Vaults: [One-time bundles ($19–$49, no subscription)](https://mint.gg/bundles)
- Custom 3D Modeling Service: [mint.gg/3d-modeling-service](https://mint.gg/3d-modeling-service) ($79 one custom model with preview before payment · $490 ten-pack · $990 25-pack · $990/mo Studio)
- **8 Free Official Claude Directory Plugins (no Mint account, `/mcp/library`):** [Three.js Games and 3D Sites](https://claude.ai/plugins/id/b79b2e83-b79f-49ff-b64c-4a8d067921c0%40anthropic-plugin-directory) · [3D Models for Roblox, Unity, Unreal & Godot](https://claude.ai/plugins/id/755eefed-3135-4f41-a857-c0565c44a699%40anthropic-plugin-directory) · [3D Icons & Clip Art](https://claude.ai/plugins/id/453b5cba-7205-4ed3-866f-fcf88db09bac%40anthropic-plugin-directory) · [Vocabulary Trainer](https://claude.ai/plugins/id/1efe4309-1858-4ced-ba82-e6e1a05bd68e%40anthropic-plugin-directory) · [Learn to Draw](https://claude.ai/plugins/id/043cb8e3-6faf-4a75-80b2-18f4a13bd17a%40anthropic-plugin-directory) · [3D Museum](https://claude.ai/plugins/id/eef13eea-8584-4502-9288-728be6402ed4%40anthropic-plugin-directory) · [Text Adventure & RPG](https://claude.ai/plugins/id/e5d70716-272e-4f10-b56f-a9bbf88ace37%40anthropic-plugin-directory) · [Bedtime Stories for Kids](https://claude.ai/plugins/id/948afea4-2894-401f-8f9b-ccbe165cf57d%40anthropic-plugin-directory)
- Free 3D Print Maker MCP (no account, 222 kinds of parametric STL/3MF parts): `https://mcp.mint.gg/mcp/print` · [Add to Claude](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=Mint%203D%20Print%20Maker&connectorUrl=https%3A%2F%2Fmcp.mint.gg%2Fmcp%2Fprint) · [Add to Cursor](https://cursor.com/link/mcp/install?name=mint-print&config=eyJ1cmwiOiJodHRwczovL21jcC5taW50LmdnL21jcC9wcmludCJ9)
- Create a Mint API key (Mint account + paid Credits; Low builds use up to 2,000 Credits; [Credit Packs from $5](https://mint.gg/packs)): https://platform.mint.gg/api-keys?utm_source=github&utm_medium=blender_readme
- Browser 3D Model API Playground (build cURL/TypeScript/Python calls): https://mint.gg/3d-model-api-playground?utm_source=github&utm_medium=blender_readme
- Blender add-on setup guide: https://docs.mint.gg/integrations/blender-addon
- Blender 3D models workflow guide: https://docs.mint.gg/guides/blender-3d-models
- Free CC0 3D models (GLB on every model page; direct FBX, OBJ+MTL, STL & USDZ on eligible Mint originals, no account): [free Blender 3D models](https://mint.gg/free-3d-models/for/blender) · [Three.js](https://mint.gg/free-3d-models/for/three-js?ref=github-mint-blender-addon) · [STL (3D printing)](https://mint.gg/free-3d-models/format/stl?ref=github-mint-blender-addon) · [All 9,659 models](https://mint.gg/free-3d-models?ref=github-mint-blender-addon)
- 3D Model Generation MCP Server (pair with Blender MCP; Mint account + paid Credits; Low builds use up to 2,000 Credits; [Credit Packs from $5](https://mint.gg/packs)): https://mint.gg/3d-mcp-server (comparison & GLB scale guide: https://mint.gg/guides/blender-mcp · docs: https://docs.mint.gg/integrations/mcp)
- Image to 3D (turn reference photos into textured Blender GLBs; Mint account + paid Credits; Low builds use up to 2,000 Credits; [Credit Packs from $5](https://mint.gg/packs)): https://mint.gg/image-to-3d
- Free local browser inspection & conversion tools (no upload, no account): [3D Viewer](https://mint.gg/3d-viewer) · [GLB Editor](https://mint.gg/glb-editor) · [FBX Viewer](https://mint.gg/fbx-viewer) · [3MF Viewer](https://mint.gg/3mf-viewer) · [glTF Validator](https://mint.gg/gltf-validator) · [Polygon Reducer](https://mint.gg/polygon-reducer) · [GLB to FBX converter](https://mint.gg/glb-to-fbx) · [GLB to OBJ converter](https://mint.gg/glb-to-obj) · [glTF to FBX](https://mint.gg/gltf-to-fbx) · [OBJ to GLB](https://mint.gg/obj-to-glb) · [GLB to STL converter](https://mint.gg/glb-to-stl) · [free online STL editor](https://mint.gg/stl-editor) · [STL Repair](https://mint.gg/stl-repair) · [Voxelizer](https://mint.gg/voxelizer) · [free 3D design software](https://mint.gg/3d-design-software)
- Free local 3D-print makers (no upload, no account): [Gridfinity Generator](https://mint.gg/gridfinity-generator) · [Lithophane Maker](https://mint.gg/lithophane-maker) · [JPG to STL](https://mint.gg/jpg-to-stl)
- Best 3D Tools by Task (modeling, sculpting, CAD, texturing & engines): https://mint.gg/best-3d-tools
- Game-Ready Assets Checklist (polycounts, scale, PBR, and export checks): https://mint.gg/game-ready-assets
- What is a GLB file?: https://docs.mint.gg/guides/what-is-a-glb-file
- Kiri Engine 3DGS Render:
  https://github.com/Kiri-Innovation/3dgs-render-blender-addon
