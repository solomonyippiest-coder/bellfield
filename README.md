# Bellfield

## ▶ [PLAY IT IN YOUR BROWSER](https://solomonyippiest-coder.github.io/bellfield/)

https://solomonyippiest-coder.github.io/bellfield/ (works on a computer or in the Meta Quest browser)

A multiplayer psychological horror game for the Meta Quest browser, with a desktop fallback. One HTML file, no install.

You are a small round gorilla in a peaceful field. It is the only peaceful place.

## Play

Use the link at the top. To host your own copy, serve `index.html` over HTTPS (VR needs it), for example with GitHub Pages: Settings → Pages → Deploy from a branch → `main` / root.

Everyone who opens the page joins the same room automatically.

| | VR | Desktop |
|---|---|---|
| Move | Push off the ground and walls with your hands | WASD, Shift to run, Space to jump |
| Turn | Right stick | Mouse |
| Torch | Trigger | F |
| Ring bells | Punch them | E or click |
| Next place | A / X | C |

The left stick also walks in VR.

**Warning:** loud jump scares, flashing images, disturbing faces and themes of psychosis.

## Build

```bash
python3 build.py
```

This packs `src/bell.html`, `lib/`, `assets/` and `sculpt/models/` into `index.html`. It only needs Python 3.

The creatures, player, hands and bell are sculpted in code in `sculpt/`. To change one, install `numpy scipy scikit-image fast-simplification xatlas pillow`, create `sculpt/out/`, run for example `python3 lurker.py` inside `sculpt/`, and copy the result from `out/` to `models/`.

## Credits

- Ambient recordings: [ESC-50](https://github.com/karolpiczak/ESC-50) by Karol J. Piczak, CC BY-NC 3.0, clips originally from freesound.org. Non-commercial use only.
- Models, CC BY, via Sketchfab/Objaverse: *Bedroom - Blender Cycles Baked* by fizzlefreshh, *Rust key* by kloworks, *Steak* by patrakeevasveta, *Polychrome Dish* by nebulousflynn, *oak trees* by bumstrum.
- Canyon rock: *Gray Stone / Mountaincliff* by hornpipe2, OpenGameArt, CC0.
- OpenGameArt: *Tileable Grass Textures - Set 1* by Cethiel (CC0); Eyeballs, Balloons, Inflatables, Pool ladder, Lowpoly bookshelf and Backrooms Builder Kit (CC0); Gibbet (CC BY 3.0); body-horror creatures by DiCocco (CC BY 4.0); floor and ceiling photos (CC BY 3.0).
- Libraries: [three.js](https://threejs.org) and [PeerJS](https://peerjs.com), both MIT.
- Jump-scare sound and some face images were found online and their owners are unknown. They are not covered by any licence here. If one is yours, open an issue and it will be credited or removed.

## Microphone

Press "let it hear you (mic)" on the front page. On the scary maps, a real scream brings up a screen for everyone on the same map. The sound level is only measured on your own device: no audio is sent or recorded.
`sculpt/hear.py` makes that picture from a render of the game's own man (`sculpt/hear_src.png`).
Body proportions were checked against the public-domain plates in *Duval's Artistic Anatomy* (Project Gutenberg 77743).
