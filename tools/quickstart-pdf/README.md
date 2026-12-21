# Quick start PDF

Builds [`QUICKSTART.pdf`](../../QUICKSTART.pdf), the illustrated learner quick start, from [`QUICKSTART.md`](../../QUICKSTART.md)
and the annotated screenshots here. The text always comes from the Markdown, so edit `QUICKSTART.md` and rebuild; never
edit the PDF.

```
cd tools/quickstart-pdf
npm install
node build.mjs            # writes ../../QUICKSTART.pdf
```

| File | |
| --- | --- |
| `lesson.mjs` | Prints any of the course's Markdown pages in the same style, for the PDF lessons in Fuuz Academy: `node lesson.mjs ../../docs/labs/lab-05.md out.pdf` |
| `build.mjs` | Splits `QUICKSTART.md` into steps (`### N. Title`), turns each step's checkboxes into numbered actions, and lays out the cover, the overview, one or more pages per step and the readiness check |
| `annotations.yaml` | Which screenshots each step shows, how they are cropped, and the callouts on them: a numbered box matches the action of the same number, `ok: true` marks what success looks like, `note` adds a label |
| `shots/raw/` | Screenshots at 1440x900 from a training application, names and emails blanked. Each JSON beside a PNG holds the page URL and the boxes of the controls it shows, which is where the callout coordinates come from |
| `brand/` | Fuuz logo and ground texture for the cover |

When a screen changes, retake its shot at 1440x900, blank any names or emails (the repository is public), update the
boxes in `annotations.yaml` and rebuild. Check every page before you commit.
