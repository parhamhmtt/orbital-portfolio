# Orbital Archive

[Explore the live observatory](https://parhamhmtt.github.io/orbital-portfolio/) · [Project directory](https://parhamhmtt.github.io/orbital-portfolio/projects.html) · [About AmirMohammad](https://parhamhmtt.github.io/orbital-portfolio/about.html)

[![Orbital Archive showing 15 projects around a central star](docs/observatory.webp)](https://parhamhmtt.github.io/orbital-portfolio/)

Each planet opens a project. Drag to rotate the system, scroll or pinch to zoom, and select a planet or its name to fly closer. Press Escape to return. The [project directory](https://parhamhmtt.github.io/orbital-portfolio/projects.html) offers the same work as a list grouped by engineering domain.

## How it works

- **Rendering** · [universe.js](universe.js) draws the star, planetary surfaces, rings and atmosphere with Three.js and GLSL. The camera follows a moving destination during flight.
- **Interaction** · [app.js](app.js) projects planets into screen coordinates and places HTML buttons around the visible controls and other labels. Keyboard users can focus a project and press Enter. Reduced motion skips the flight.
- **Content** · [build.py](build.py) generates the static pages from [projects.json](projects.json) and the case studies. Each project ID connects the planet, screenshot, detail page and source repository.

## Run locally

From the repository root, run the following with Python 3.

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000/). The generated HTML and Three.js module are committed, so you only need to rebuild after editing the content or templates.
