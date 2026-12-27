# Contributing

Contributions are very welcome! 💚 Whether you built the robot with your kid, found a mistake, or have an idea: we'd love to hear from you.

## Ways to help

- **Share your build**: open an issue with a photo or a short video. It is the best motivation!
- **Report a problem**: a part that doesn't fit, a wrong size, a firmware bug, unclear instructions. Please add what printer/material or board you used and, if possible, a photo.
- **Improve the docs**: typos, clearer steps, translations (German, French, Italian … are welcome).
- **Add features**: new accessories (trailers, tools, LEGO adapters), firmware features, sensors, game levels.

## How to contribute

1. **Fork** the repository and create a branch from **`dev`** (not `main`):
   `git checkout dev && git checkout -b my-change`
2. Make your change. Keep it small and focused on one thing.
3. Open a **pull request into `dev`**. Describe what you changed and why, and add a picture for anything you can see (a part, a render, a photo).
4. We review it, and when everything has been tested, `dev` is merged into `main`.

`main` is protected and always holds the last tested version. Nobody pushes to it directly.

## Guidelines

- **Safety first.** This is a robot for children. Changes must not weaken the safety measures: the battery fuse, the motor voltage limit, the stop when the controller disconnects, the screwed battery hatch. Keep small parts and sharp edges in mind.
- **No glue, no soldering** where it can be avoided. Parts should be screwed or plugged together.
- **3D parts**: change the parametric source in `hardware/*/source/` and include updated print files.
- **Firmware**: say on which board you tested it. Untested code is fine, but mark it as untested.
- **Licenses**: by contributing, you agree that your code is released under the MIT License (see `LICENSE`) and your 3D models, docs and images under CC BY-SA 4.0 (see `LICENSE-HARDWARE`).

## Questions

Open an issue. Be kind: many people here are building their very first robot, often together with a child. 🤖
