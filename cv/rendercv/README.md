# CV rendering with RenderCV (optional)

`cv.yaml` is your CV as data, in [RenderCV](https://github.com/rendercv/rendercv) 2.8 format. The `tailor-cv` skill
copies it to `applications/<job-id>/cv.yaml` with the content tailored to one job and, if RenderCV is installed,
renders a PDF. Without RenderCV you still get `cv.md` per application to paste into a CV of your own.

The `cv.yaml` shipped here is an **example for a made-up person**. `/setup` (Step 7, "PDF CVs") or the request
*"make cv/rendercv/cv.yaml from my profile"* replaces it with yours, using only facts from `profile/cv.md`.

## Designs
`designs/` holds four one-page A4 looks. Pick your default in `profile/preferences.md` → Application preferences.
- `classic`: navy, sans-serif, left-aligned header
- `engineeringresumes`: black, serif, centered header
- `moderncv`: teal, sans-serif, dates in a left column
- `sb2nov`: New Computer Modern serif, small-cap headings, full-width rules

## Install (once per machine, Python 3.12+)
```bash
cd cv/rendercv
python3 -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Render
```bash
python render.py                                                              # all designs → build/cv-<design>.pdf
rendercv render cv.yaml --design designs/classic.yaml --output-folder build/classic   # one design
```
The first render may download Typst packages. `build/`, `.venv/` and `previews/` are git-ignored.
Docs: https://docs.rendercv.com
