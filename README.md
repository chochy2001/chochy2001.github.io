# chochy2001.github.io

Static bridge page for the old Formulae Pro web address. The web app now lives at
<https://app.formulaeapps.com/> and the official site at <https://formulaeapps.com/>
(source: `CAPDESIS/formulaeapps`). Nothing in this repository is the app itself, so there is no build.

## What is served

- `index.html`: bridge page with links to the app, the official site, support, privacy and terms.
  Marked `noindex, follow` so search engines keep indexing `formulaeapps.com`.
- `404.html`: Spanish not-found page for old Flutter paths, with links to the app, the official site and support.
- `favicon.png`: 32x32 icon, the one in use by Formulae Pro. There is no web app manifest on purpose:
  this page only points to the real app, so browsers must not offer to install it.
- `.nojekyll`: GitHub Pages serves the files as they are, without running Jekyll.

## Same origin, other sites

`chochy2001.github.io` also serves project sites from other repositories, for example
`/Neovim-Vim_Configuration/`. For that reason this repository has no `robots.txt`
(a root `Disallow` would block those sites); indexing is controlled with the `robots` meta tag.

## Checks

```sh
python3 -I -m unittest discover -s tests
```

`tests/` checks that there is no manifest or stale icon/splash assets, that every asset is referenced, light and dark contrast
(WCAG AA), focus styles, the 404 page and the SEO metas. CI (`.github/workflows/ci.yml`)
runs the same command on every pull request and on pushes to `main`.

## Not covered here

`/version.json` cannot carry the deployed commit while Pages builds from the branch
(`legacy` mode); it needs a Pages workflow deployment, which is a repository setting.
Branch rules and vulnerability alerts are also repository settings, not files.
