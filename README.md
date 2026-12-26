# The Truth

**[Visit the library](https://ironfaith.github.io/the-truth-library/)** · [Compare churches](https://ironfaith.github.io/the-truth-library/traditions.html) · [Find sources](https://ironfaith.github.io/the-truth-library/sources.html)

A Scripture-first discussion library for comparing the claims of Christianity and traditions that confess Jesus as God. Read [the method](method.md) before proposing a change. To report a correction, open an issue with the claim, the passage or document section and an explanation of what changes.

## How the guide works

The home page asks one question at a time. `guide.py` routes readers to a first visit, the Catholic and Protestant comparison, their own church, the case for Jesus or a question about the Bible. Back returns to the last choice and Home resets the route. Keep detailed sources and competing readings inside the answer rather than making readers visit the research library first.

`answers.md` supplies the [Catholic and Protestant path](https://ironfaith.github.io/the-truth-library/index.html?start=catholic). Use `## debate-slug | Short topic | Plain question?` followed by five paragraphs: Catholic view, Protestant view (name differences), biblical assessment, church source links and a practical question for a visit. These answers appear on the existing debate URLs and share the same source index.

[Suggest a first visit](https://ironfaith.github.io/the-truth-library/index.html?start=evidence) gives an editorial judgment on a selected question, a competing reading and a practical test. Edit the paired visits in `guide.py`. The order is a suggested investigation, not a ranking of whole denominations.

[Match my beliefs](https://ironfaith.github.io/the-truth-library/index.html?start=visit) uses three questions in `visits.py` based on the confessions cited in `traditions.md` and `teachings.md`. `library.js` counts matching emphases, ignores skips and shows ties. All skips give two contrasting examples. The page uses browser history for Back; answers are not sent to a server. A Maps link searches for the selected tradition near the visitor.

To add a teaching, use `## debate-slug | Plain-language question?` in `teachings.md`. Follow with a biblical assessment, a dated historical witness and one list item per church: `- church-key: Short answer. [Document and section][reference]`. Identify silence or variation explicitly. The build checks all six entries, adds links from the debate and indexes the exact sources under `sources.html?page=topic-debate-slug`. Readers pick one church at a time, then a question. The resulting comparison link can be shared, e.g. `traditions.html?left=roman-catholic&right=eastern-orthodox&topic=papacy`.

`guide.py` defines the alternative path for readers exploring Jesus. Its reading links use fragments to show progress, the next question and a concluding assessment. Direct links to the same articles retain their normal reading order. The full question index is at `topics.html`.

## Add a question

Append a heading to `debates.md` using `# unique-slug | Category | Question?`. The first paragraph becomes the conclusion. The second opens the optional argument. Start each remaining paragraph with a short bold label for its expandable section. Include the strongest objection, history and discussion question. Link a full study when available.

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
