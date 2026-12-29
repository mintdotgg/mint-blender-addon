# Changelog

## 0.2.1 - 2026-12-29

- Fix stale free `"5,000 Credits"` onboarding copy in the Mint Blender panel and link directly to one-time Credit Packs from $5 (`https://mint.gg/packs`).
- Add Mint `/packs`, `/pricing`, `/bundles`, `/3d-modeling-service`, and `/mcp/print` links plus 1-click Claude and Cursor MCP install links in `README.md`.

## 0.2.0 - 2026-12-18

- Add a Free CC0 Library section: search Mint's 8,500+ free CC0 3D models by name, category or style and import any of them as GLB without a Mint account. The catalog loads from the public `mintdotgg/free-3d-models` GitHub repository, is cached on disk for a day (with an offline fallback), and models download from `cdn.mint.gg`.
- Add direct onboarding links (Sign in / Get Mint Credits from $5, Free CC0 Models, API Keys, and Setup & Troubleshooting Guide) in the Mint Blender panel.
- Surface RFC 9457 `how_to_fix` hints, KIRI Engine release URLs, and actionable offline/network error recovery messages in the panel.
- Return HTTP 400 with recovery guidance on OAuth loopback errors and recover cleanly from corrupt local OAuth token or empty cached asset files via atomic writes.

## 0.1.1 - 2026-11-05

- Keep Log Out and account replacement effective when an earlier login finishes late.
- Prevent a delayed asset refresh from restoring the previous account's assets.

## 0.1.0 - 2026-06-10

- Initial public release of the Mint Blender add-on.
- Browse Mint models, worlds, and asset packs from Blender.
- Import durable Mint GLB models into the current Blender scene.
- View Mint world splats through the Kiri Engine 3DGS Render add-on.
- Control imported splats with Render Mode, Point Cloud, Update View, and Auto
  Update controls.
