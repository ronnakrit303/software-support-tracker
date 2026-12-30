# Aurora animation dependencies

Only the homepage loads these ES modules. GSAP handles the entrance and pointer motion. Three.js renders the optional WebGL shader. The runtime serves both from the app and the page loads no third-party scripts.

- `gsap-3.15.1.js` uses the [GSAP Standard License](https://gsap.com/standard-license/) and retains the package copyright notices.
- `three-0.188.0.js` uses the [MIT License](THREE-LICENSE.txt).

To rebuild in a scratch directory outside the application source, install the pinned npm packages:

```sh
npm install --ignore-scripts --no-audit --no-fund --save-exact gsap@3.15.1 three@0.188.0 esbuild@0.28.2
```

Create `gsap-entry.js` containing `export { gsap } from "gsap";` and `three-entry.js` containing `export { Mesh, OrthographicCamera, PlaneGeometry, Scene, ShaderMaterial, WebGLRenderer } from "three";`. Run esbuild for each entry:

```sh
npx --no-install esbuild gsap-entry.js --bundle --platform=browser --format=esm --minify --legal-comments=inline --outfile=gsap-3.15.1.js
npx --no-install esbuild three-entry.js --bundle --platform=browser --format=esm --minify --legal-comments=inline --outfile=three-0.188.0.js
```

Copy the outputs and `node_modules/three/LICENSE` to this directory. Production uses the checked-in assets through FastAPI StaticFiles.
