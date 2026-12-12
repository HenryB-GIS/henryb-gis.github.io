# Henry Briscoe — geospatial portfolio

[English portfolio](https://henryb-gis.github.io/) · [Portfolio auf Deutsch](https://henryb-gis.github.io/de/)

A small, responsive static site introducing selected published projects. Each summary links to evidence, methods and limitations in its project repository. Coursework being prepared is labelled separately and private preparation repositories are not linked.

## Maintain the site

Edit `index.html` and `de/index.html` together. Both use `style.css`. The language links work without cookies or browser detection. The interactive demos and technical repositories remain in English. There is no build step, JavaScript dependency, external font or analytics service. Preview with `python -m http.server 8000` and open http://localhost:8000. GitHub Pages serves the root of `main` and serves the German version under `/de/`.

Before publishing, check project claims against their repository, verify links and keyboard navigation, and inspect both a narrow and wide viewport. Preserve authorship, AI-assistance disclosures and the distinction between numerical precision and real-world accuracy.

The site summarises existing work; it does not rerun or independently validate the analyses. Third-party datasets and thesis figures are not redistributed here.


Run `python -m unittest discover -s tests -v` to compare navigation, project destinations, localised numbers and plot positions. The checks run offline. Test the live demos manually after deployment.
