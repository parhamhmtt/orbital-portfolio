# Orbital Archive sync

Use Python 3.10+ and two separate local working copies. With orbital-portfolio and parhamhmtt.github.io checked out side by side, run these commands from the orbital-portfolio root.

```sh
cd tools/sync
python3 -m unittest -v
python3 sync.py ../.. ../../../parhamhmtt.github.io --dry-run --diff
python3 sync.py ../.. ../../../parhamhmtt.github.io --apply --diff
```

The destination homepage must already reference `/orbital-portfolio/assets/`. This guard helps catch a wrong destination directory.

Preview is the default. Apply asks you to type APPLY after displaying the plan. Review any local edits first. Per-file replacement is atomic, but the batch has no rollback. A failed write can leave a partial update. Inspect git status and git diff in each checkout. No Git operations run.

Only use trusted source code. The script runs build.py with projects.json in a temporary directory, not a security sandbox. It updates generated HTML in both trees and copies app.js, universe.js and style.css to the main site with asset URLs rewritten. Edit the generator or source files to make persistent changes. Extra HTML is reported and retained. Remove obsolete pages manually after review.

The main site relies on the project site at /orbital-portfolio/assets/. Publish new assets there first. The validator checks local files, HTML IDs and project selectors, CSS URLs and the current renderer's imports and image patterns. It does not execute browser code, test external URLs or verify live deployment. Extend the patterns and STATIC list if the site adds new runtime dependencies.
