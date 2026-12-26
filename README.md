# The Truth

**[Visit the library](https://ironfaith.github.io/the-truth-library/)** · [Compare churches](https://ironfaith.github.io/the-truth-library/traditions.html) · [Find sources](https://ironfaith.github.io/the-truth-library/sources.html)

A Scripture-first discussion library for comparing the claims of Christianity and traditions that confess Jesus as God. Read [the method](method.md) before proposing a change. To report a correction, open an issue with the claim, the passage or document section and an explanation of what changes.

## Add a question

Append a heading to `debates.md` using `# unique-slug | Category | Question?`. The first paragraph becomes the short answer. Use short, labeled paragraphs for the biblical case, strongest objection, history, assessment and discussion question. Link a full study when available.

- Write `{John 1:1-18}` for linked Scripture. Shared texts use ESV; 1 and 2 Maccabees use NABRE.
- Use ordinary Markdown links or add a reusable definition in `references.md`. Give the author, work and section in the link. The source page is built from these links, grouped by URL, with links back to each citing page. Use `names` in `build.py` if a document needs a standalone title.
- The comparison and evidence standard live in `traditions.md` and `method.md`. Register longer public studies from `studies/` in the `studies` dictionary in `build.py`. Review every file for public release. Keep personal notes out of this repository.

## Preview and publish

With Python 3.12, from this directory:

```sh
python -m pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory _site
```

Open `http://localhost:8000/`. The build checks internal links, fragments, primary headings and the eight speaker-note sections. Inspect external texts and source claims manually. Push to `main` to rebuild and deploy through GitHub Pages. The generated `_site/` folder is disposable. The site uses local assets and client-side search; no database or search service is required.
