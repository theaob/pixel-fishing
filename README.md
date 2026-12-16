# Pixel Fishing

A 2.5D mobile diving game set off a Black Sea village. Dive, harpoon fish and get back to the boat before your air runs out, while every catch adds weight that slows you down and burns more air. Sell the haul and upgrade your gear between short dives.

Built with three.js, targeting Android (packaged later with Capacitor).

## Prototype

`prototype/index.html` is a single-file web build that tests the core dive loop:

- Air and carry weight, with slowdown tiers at 50% and 80% load and slow sinking above 80%
- Four fish (hamsi, istavrit, lüfer, kalkan), stinging jellyfish
- Bag with fish release, lamp beam in the dark, medium blackout penalty (keep half the haul by value)
- Sell on the boat, upgrade bag, tank and lamp (saved in localStorage)
- Temel is a paper-doll puppet cut from the character sheet in `art/temel/` (swims, kicks, aims the harpoon, swaps faces to react; sips tea on the boat between dives). After changing the sheet, rebuild the inlined atlas with `cd art/temel && python3 cut_parts.py temel_sheet.png /tmp/parts && python3 build_atlas.py /tmp/parts temel_atlas ../../prototype/index.html` (needs Pillow, NumPy, SciPy)

Run it by opening the file through any static server, for example `npx serve prototype`. Controls: drag on the lower left to swim and tap to fire on touch screens; WASD, click and Space on a keyboard.

Design doc: https://claude.ai/artifact/61hzJAUPfXakne94cnSCh6

## Android build

The app is packaged with [Capacitor](https://capacitorjs.com/). `npm run build` copies the prototype into `www/` with a local copy of three.js so the app works offline.

Every push to `main` and every pull request runs the **Android build** GitHub Actions workflow, which produces two separate artifacts named after the game and the version in `package.json`:

- `PixelFishing-v<version>-debug-apk`: unzip and install `PixelFishing-v<version>-debug.apk` on your phone (allow installing from unknown sources).
- `PixelFishing-v<version>-unsigned-aab`: the release App Bundle for Google Play. It still needs signing with an upload key before it can go to the Play Console.

`versionCode` is the CI run number, so every build counts as newer.

To build locally (Node 24+, JDK 21, Android SDK):

```sh
npm ci
npm run build
npx cap add android   # first time only
npx cap sync android
cd android && ./gradlew assembleDebug
```
