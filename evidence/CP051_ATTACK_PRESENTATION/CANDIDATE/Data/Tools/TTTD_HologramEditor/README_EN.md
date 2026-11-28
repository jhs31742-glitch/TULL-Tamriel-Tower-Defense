## CP049

The uploaded user layout is the current preset. A first-person perspective panel supports camera-relative position fields and screen dragging without modifying the third-person layout. Preview camera height, horizontal FOV and pitch are reference settings only; they do not read or modify Skyrim cameras. Export still uses the existing actor-feet coordinate contract.

## CP048 controls

Use the First-person / Third-person buttons to adjust each view independently. The compact toolbar exposes XYZ, overall scale, panel width and height. The installed preset matches FP [-28,45,105] and TP [-4,26,87]. On supported Chrome/Edge browsers, connect the game layout JSON and explicitly save to it; external file edits are rejected until reconnected. Otherwise export JSON and replace the installed layout file. Preview cameras are schematic; in-game FOV and hands are not simulated. No installed position was automatically changed.

# TTTD Hologram Layout Editor

Open index.html in a desktop browser. This TTTD-specific copy reuses the engine and editing UI from BasicAttackMagic/tools/formation_editor. The original files are unchanged.

Choose the first-person or third-person variant, drag the blueprint center in the orthographic views, and adjust position, rotation and scale using the sliders. X is right, Y forward, Z up, in Skyrim game units; angles are degrees. The origin is actor feet. Copy the current layout to the other view if desired.

Use **TTTD 배치 JSON 저장** to export TTTD_Hologram_Layout.json. The generic set export preserves the original Formation Editor library schema; TTTD_Hologram_Formation.json can be imported by the original editor.

This is an offline placement editor. The stick figure and blueprint are schematic, not an actual NIF/game-camera renderer. Automatic game application is not connected yet; the future native hologram renderer must consume the layout contract. The installed DEV version remains 0.6.11-cp041.

Browser storage uses a separate tttdHologram namespace. Keep portable JSON backups. See README_KR.md for the full TTTD adapter contract, FORMATION_README_EN.md for the reused editor's controls, and PROVENANCE.json for source hashes.
