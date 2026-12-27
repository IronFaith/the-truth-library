# The Truth

**[Visit the library](https://ironfaith.github.io/the-truth-library/)** · [Compare churches](https://ironfaith.github.io/the-truth-library/traditions.html) · [Find sources](https://ironfaith.github.io/the-truth-library/sources.html)

A Scripture-first discussion library for comparing the claims of Christianity and traditions that confess Jesus as God. Read [the method](method.md) before proposing a change. To report a correction, open an issue with the claim, the passage or document section and an explanation of what changes.

## How the guide works

`build.py` defines five primary destinations and a grouped menu shared by every screen. Menu tools and church profiles also appear in search. The Library (`studies.html`) groups manuscript exploration, sources, method, studies and group materials. `library.js` ranks title matches first and keeps keyboard order aligned with the results.

Questions use Answer, Evidence and Reflect. Keep each study section under a level-two heading: the reader uses these headings for section navigation and preserves their links. Slides and the discussion handout use the same controls. Print reveals every section. Guided `#read-…` links retain their reading path when changing sections.

The studies on [resurrection testimony](https://ironfaith.github.io/the-truth-library/witnesses.html), [church authority](https://ironfaith.github.io/the-truth-library/authority.html) and [printed Bibles](https://ironfaith.github.io/the-truth-library/exclusion-study.html#what-printers-actually-did) connect to the short answers through `explorer.case_link()`. Start each list entry in these maps with a bold label. Keep authority section headings aligned with the church keys in `visits.py`. Source backlinks open the first section that cites the document.

`guide.py` opens with [Find my church](https://ironfaith.github.io/the-truth-library/explore.html), the comparison chart and an interactive sample. [Guide me through it](https://ironfaith.github.io/the-truth-library/index.html?start=guide) offers five starting points. A reader’s background changes the reading order, never the editorial assessment. If the name is unknown, the [service clues](https://ironfaith.github.io/the-truth-library/index.html?start=identify) suggest how to confirm it. Use the search icon or `/` to find a question.

The homepage presents a guided explanation without requiring a search. `explorer.story` orders the 14 questions and supplies short prompts. Keep yes/no questions aligned with `visits.claims`. The two-church view uses the intersection with `local_example()`, the same records as the worksheet introduction. Share a step with `?lesson=canon` or `?lesson=scripture&view=local`. These parameters select content, never a personal answer. The visible passage note on each question comes from the direct observation in `exercises.md` or the first labeled passage in `evidence.md`.

`explorer.py` renders the family map, congregation worksheet, manuscript activity and conclusions. [Catholic vs. non-denominational](https://ironfaith.github.io/the-truth-library/explore.html?church=independent) pairs existing church records with one documented example, Grace Community Church. Use `&with=baptist` or another tradition key to change the comparison. Keep the congregation’s own statements distinct from inferences. `#worksheet` compares only documented answers entered on the page. It does not assign a denomination, record the responses in My Journey or treat independent churches as a seventh confession. `churches.html` is still the original article.

`build.py` bundles the evidence records with `explorer.js` and combines `explorer.css` with the base stylesheet. The four-step viewer uses the chart’s short answers, `teachings.md` for church statements and history, and `evidence.md` for passage notes and objections. Add one `Topic | Passage | Direct observation | Further inference | Explanation` line to `exercises.md` per chart topic. The exercise tests what the passage says directly. A further inference may still be sound. Keep the new passage among the cited sources.

`timeline.md` supplies the dated scenes on [Church history](https://ironfaith.github.io/the-truth-library/timeline.html). Each era starts with `# Name`, then blank-line-separated blocks of three lines: `anchor | date | topic | title`, sourced account, and question. Keep anchors stable. `timeline.py` draws a plate for each era and builds [teaching maps](https://ironfaith.github.io/the-truth-library/timeline.html#map-canon) from the exercises, historical notes and comparison rows. Pair each exercise’s inference with a plain-English question in `timeline.questions`. Dates mark witnesses, not necessarily origins.

`journey.js` uses browser local storage for opened questions, reading paths, optional responses, saved churches and the last match with its reasons. [My Journey](https://ironfaith.github.io/the-truth-library/journey.html) prioritizes unresolved questions and lets a reader remove items or clear saved progress. There is no account or cross-device sync. Browser history handles Back within the guide separately.

The optional `church` field highlights a tradition independently of `churches` (visit plans), reflections, and matching. `independent` supplies questions to ask locally and `unsure` links to service clues. Never infer affiliation from browsing or assume a congregation teaches what Grace Community teaches.

`answers.md` opens with an editorial judgment, its biblical rationale, the strongest Catholic reply and what would change it. These sources appear under `sources.html?page=index`. For the [side-by-side comparison](https://ironfaith.github.io/the-truth-library/index.html?start=catholic), use `## debate-slug | Short topic | Plain question?` followed by a `Catholic summary | Protestant summary` line and five paragraphs: Catholic view, Protestant view (name differences), assessment, church source links (Catholic first, then Protestant) and a practical question. Set the row order in `build.py` under `short_answers`. `publisher` identifies the host and `source_notes` explains what to look for in individual texts.

[Suggest a first visit](https://ironfaith.github.io/the-truth-library/index.html?start=evidence) gives an editorial judgment on a selected question, a competing reading and a practical test. Edit the paired visits in `guide.py`. The order is a suggested investigation, not a ranking of whole denominations.

[Match my beliefs](https://ironfaith.github.io/the-truth-library/index.html?start=visit) uses three questions in `visits.py` based on the confessions cited in `traditions.md` and `teachings.md`. `library.js` counts matching emphases, ignores skips and shows ties. Skipping everything offers a baptism comparison and service clues without selecting a church. The page uses browser history for Back; answers are not sent to a server. A Maps link searches for the selected tradition near the visitor.

To add a teaching, use `## debate-slug | Plain-language question?` in `teachings.md`. Follow with a biblical assessment, a dated historical witness and one list item per church: `- church-key: Short answer. [Document and section][reference]`. Identify silence or variation explicitly. The build checks all six entries, adds links from the debate and indexes the exact sources under `sources.html?page=topic-debate-slug`.

In `visits.py`, add a matching row in `claims` for a statement with six documented yes/no readings or `summaries` for six short phrases in `churches` key order. Never score silence as rejection. `readings()` supplies the chart, homepage and profiles. Filters compare identical short answers among visible churches. Counts per binary statement show how many say yes, not biblical accuracy. Select a cell for the evidence viewer or a row heading for inline sources. Share a profile or pair with `traditions.html?left=roman-catholic&right=eastern-orthodox`, adding `&topic=papacy` to open the supporting documents.

`guide.py` defines the alternative path for readers exploring Jesus. Its reading links use fragments to show progress, the next question and a concluding assessment. Direct links to the same articles retain their normal reading order. The full question index is at `topics.html`.

## Add a question

Append a heading to `debates.md` using `# unique-slug | Category | Question?`. The first paragraph becomes the conclusion. The second opens the optional argument. Start each remaining paragraph with a short bold label for its expandable section. Include the strongest objection, history and discussion question. Link a full study when available.

Add a matching `# unique-slug` block in `evidence.md`. Unless `answers.md` already supplies the two views, start with `Compare | First label | First explanation | Second label | Second explanation`. Add at least two `Kind | Passage | Takeaway | Context` lines using Explicit, Strong inference, Disputed, Counterpoint, Historical or Uncertain. Finish with `Objection | ...` and `Test | ...`. These passages are indexed automatically. Keep the text’s direct claims distinct from interpretations, especially when the authority of the book itself is disputed.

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
