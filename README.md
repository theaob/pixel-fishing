# Pixel Fishing

A 2.5D mobile diving game set off a Black Sea village, with other seas to sail to. Dive, harpoon fish and get back to the boat before your air runs out, while every catch adds weight that slows you down and burns more air. Sell the haul and upgrade your gear between short dives.

All text in the game is in Turkish.

Built with three.js, targeting Android (packaged later with Capacitor).

## Prototype

`prototype/index.html` is a single-file web build that tests the core dive loop:

- Air and carry weight, with slowdown tiers at 50% and 80% load and slow sinking above 80%
- Four seas to dive in, picked in the harbour menu: the Black Sea is open from the start, and the Mediterranean (250 coins), Red Sea (800) and Pacific (2000) are each opened once. Every sea has its own four fish, water, sea floor and shore; they are the `SEAS`, `FISH` and `SHAPES` lists in `prototype/index.html`
- Stinging jellyfish that can be harpooned but sell for less than any fish
- Bag with fish release, lamp beam in the dark, medium blackout penalty (keep half the haul by value)
- A new generated dive site for every dive: six sea floor shapes, different plants, landmarks and fish. The harbour menu describes the next site; add `?map=123` to the address to open one particular map, and `&sea=akdeniz` (or `kizildeniz`, `okyanus`) to put it in another sea, even one that is still closed
- Story mode, chapter 1 ("Dedemin Sandığı", grandfather's chest): two dives with goals on a fixed map, joined by short scenes on the boat. The scenes, goals and lines are the `STORY` list in `prototype/index.html`
- Sell on the boat, upgrade bag, tank and lamp (saved in localStorage)

Run it by opening the file through any static server, for example `npx serve prototype`. Controls: drag on the lower left to swim, press Ateş (Shoot) to fire at the marked fish or tap to aim yourself; on a keyboard, WASD to swim, Space to shoot and click to aim.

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
