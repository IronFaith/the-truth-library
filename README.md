# The Truth

**[Visit the library](https://ironfaith.github.io/the-truth-library/)** · [Compare churches](https://ironfaith.github.io/the-truth-library/traditions.html) · [Find sources](https://ironfaith.github.io/the-truth-library/sources.html)

A Scripture-first discussion library for comparing the claims of Christianity and traditions that confess Jesus as God. Read [the method](method.md) before proposing a change. To report a correction, open an issue with the claim, the passage or document section and an explanation of what changes.

## How the guide works

The three main links open Churches, Compare and Questions directly. The menu and footer include the Library and My Journey. Search includes menu tools and church profiles. The Library (`studies.html`) groups manuscripts, sources, method, studies and group materials. `library.js` ranks title matches first and keeps keyboard order aligned with the results.

The reference layout takes its orientation cues from [Wikimedia’s table-of-contents reader tests](https://www.mediawiki.org/wiki/Reading/Web/Desktop_Improvements/Features/Table_of_contents) and the [list-detail layout](https://developer.android.com/develop/ui/compose/layouts/adaptive/list-detail). Keep the index visible, mark the current location and show the evidence next to the choice. On phones the illustrated tree stays above the profile; very short windows allow it to scroll. [Churches](https://ironfaith.github.io/the-truth-library/explore.html?church=baptist) changes the profile in place. Choosing Christianity restores the shared starting point. The separate dashed entry represents affiliation, not another confession.

[Show on tree](https://ironfaith.github.io/the-truth-library/explore.html?topic=communion) displays the six short answers from `visits.readings()`. The same color groups matching wording within a teaching, not identical theology, lineage or a judgment of truth. The outline marks the selected church. Select a branch for its own document or Christianity for the overview. A profile teaching opens the same comparison in place (`?church=baptist&topic=infants`). Use **Clear topic** to return to the profile. Non-denominational churches get a question to ask locally.

[Questions](https://ironfaith.github.io/the-truth-library/topics.html) puts related questions in rows of three. Each title opens the article directly. **Short answers** shows or hides the summaries together (`?answers=1` or `?answers=0`); the default depends on available space. Full question titles remain searchable. Each article shows the competing views, passage findings, objections, revision test and optional reflection together. Keep the full argument and further passage context in one disclosure. Study and discussion indexes use level-two headings. Select a section or use **Read all** (`#read-all`); print includes all sections. Guided `#read-…` links retain their reading path.

The studies on [resurrection testimony](https://ironfaith.github.io/the-truth-library/witnesses.html), [church authority](https://ironfaith.github.io/the-truth-library/authority.html) and [printed Bibles](https://ironfaith.github.io/the-truth-library/exclusion-study.html#what-printers-actually-did) connect to the short answers through `explorer.case_link()`. Start each list entry in these maps with a bold label. Keep authority section headings aligned with the church keys in `visits.py`. Source backlinks open the first section that cites the document.

The homepage puts six illustrated destinations above the shared belief about Jesus. `reference.py` owns the line drawings, destination links and question summaries. The lesson index links directly to each teaching with a short answer, Bible observation and historical witness. **Read all** (`#all-beliefs`) opens the full guide, including in paired views. [Help me get started](https://ironfaith.github.io/the-truth-library/index.html?start=guide) offers alternative reading paths. [Service clues](https://ironfaith.github.io/the-truth-library/index.html?start=identify) help visitors who don’t know their affiliation. Use the search icon or `/` to find a question.

Select a historical point on the tree (`explore.html?era=early`, `east-west`, `reformation` or `branches`) for the documents and biblical questions behind the diagram. `explorer.turning_points()` connects each point to a dated scene and a teaching map. The diagram follows the six examples here; other Christian families have different histories.

Two selected traditions open [What changes?](https://ironfaith.github.io/the-truth-library/traditions.html?left=baptist&right=lutheran). `pairGroups` in `library.js` orders the matrix and guided lessons together. Check each new row against the documents: agreement on a narrow claim can coexist with different reasons. Use the middle group when the texts address different questions or differ in emphasis. The guide respects an explicitly named lesson. Independent congregations have no assumed comparison group.

History pairs each selected event with its teaching map. A `#map-…` link puts the map first. The source library starts with a worked example, searches all records, and lets readers expand any long result set in one action (`show=all`).

`explorer.story` orders the questions and explains each disagreement. `teachings.md` supplies titles and church positions. `lesson_notes` pairs observations from `exercises.md` with additional passages where needed. [Compare](https://ironfaith.github.io/the-truth-library/traditions.html) shows all six traditions immediately. Selecting two names opens their sourced comparison. Share a section with `?lesson=canon` or `?lesson=scripture&left=anglican&right=baptist`. The resume link remembers the lesson and comparison in this browser, never a personal answer.

The [non-denominational profile](https://ironfaith.github.io/the-truth-library/explore.html?church=independent) starts with no comparison selected. `?lesson=scripture&view=independent&with=baptist` pairs a tradition with questions to ask a local congregation. `local_questions()` covers all 14 topics. `local_example()` provides seven optional sourced examples from Grace Community Church, California. The legacy `?lesson=scripture&view=local` opens the Catholic and Grace example. `#worksheet` compares only answers entered on the page. It does not assign a denomination, record responses or treat independent churches as a seventh confession.

`build.py` bundles the evidence records with `explorer.js` and combines `explorer.css` with the base stylesheet. One evidence panel shows church statements and history from `teachings.md` alongside passage notes and objections from `evidence.md`. Add one `Topic | Passage | Direct observation | Further inference | Explanation` line to `exercises.md` per chart topic. The exercise tests what the passage says directly. A further inference may still be sound. Keep the new passage among the cited sources.

`timeline.md` supplies the dated scenes on [Church history](https://ironfaith.github.io/the-truth-library/timeline.html). Each era starts with `# Name`, then blank-line-separated blocks of three lines: `anchor | date | topic | title`, sourced account, and question. Keep anchors stable. `timeline.py` draws a plate for each era and builds [teaching maps](https://ironfaith.github.io/the-truth-library/timeline.html#map-canon) from the exercises, historical notes and comparison rows. Pair each exercise’s inference with a plain-English question in `timeline.questions`. Dates mark witnesses, not necessarily origins.

`journey.js` uses browser local storage for opened questions, reading paths, optional responses, saved churches and the last match with its reasons. [My Journey](https://ironfaith.github.io/the-truth-library/journey.html) prioritizes unresolved questions and lets a reader remove items or clear saved progress. There is no account or cross-device sync. Browser history handles Back within the guide separately.

The optional `church` field highlights a tradition independently of `churches` (visit plans), reflections, and matching. `independent` supplies questions to ask locally and `unsure` links to service clues. Never infer affiliation from browsing or assume a congregation teaches what Grace Community teaches.

`answers.md` opens with an editorial judgment, its biblical rationale, the strongest Catholic reply and what would change it. These belong on the conclusions page with `sources.html?page=conclusions`. For the [side-by-side comparison](https://ironfaith.github.io/the-truth-library/index.html?start=catholic), use `## debate-slug | Short topic | Plain question?` followed by a `Catholic summary | Protestant summary` line and five paragraphs: Catholic view, Protestant view (name differences), assessment, church source links (Catholic first, then Protestant) and a practical question. Set the row order in `build.py` under `short_answers`. `publisher` identifies the host and `source_notes` explains what to look for in individual texts.

[Suggest a first visit](https://ironfaith.github.io/the-truth-library/index.html?start=evidence) gives an editorial judgment on a selected question, a competing reading and a practical test. Edit the paired visits in `guide.py`. The order is a suggested investigation, not a ranking of whole denominations.

[Match my beliefs](https://ironfaith.github.io/the-truth-library/index.html?start=visit) uses three questions in `visits.py` based on the confessions cited in `traditions.md` and `teachings.md`. `library.js` counts matching emphases, ignores skips and shows ties. Skipping everything offers a baptism comparison and service clues without selecting a church. The page uses browser history for Back; answers are not sent to a server. A Maps link searches for the selected tradition near the visitor.

To add a teaching, use `## debate-slug | Plain-language question?` in `teachings.md`. Follow with a biblical assessment, a dated historical witness and one list item per church: `- church-key: Short answer. [Document and section][reference]`. Identify silence or variation explicitly. The build checks all six entries, adds links from the debate and indexes the exact sources under `sources.html?page=topic-debate-slug`.

In `visits.py`, add a matching row in `claims` for a statement with six documented yes/no readings or `summaries` for six short phrases in `churches` key order. Never score silence as rejection. `readings()` supplies the chart, maps and profiles. Counts per binary statement show how many say yes, not biblical accuracy. Select a cell for the evidence viewer or a row heading for inline sources. The six-church phone view groups identical answers under each heading. Share a profile or pair with `traditions.html?left=roman-catholic&right=eastern-orthodox`, adding `&topic=papacy` to open the supporting documents.

`guide.py` defines the alternative path for readers exploring Jesus. Its reading links use fragments to show progress, the next question and a concluding assessment. Direct links to the same articles retain their normal reading order. The full question index is at `topics.html`.

## Add a question

Append a heading to `debates.md` using `# unique-slug | Category | Question?`. Add a concise label in `guide.question_rows`, a short answer in `guide.findings`, a symbol and a summary in `reference.py`. The build checks that every question appears exactly once. The summary defines the claim, identifies who holds it and grades the stated assessment. Keep the first two paragraphs of the full argument for the conclusion and initial reasoning. Start each remaining paragraph with a short bold heading. Include the strongest objection, history and discussion question. Link a full study when available.

Add a matching `# unique-slug` block in `evidence.md`. Unless `answers.md` already supplies the two views, start with `Compare | First label | First explanation | Second label | Second explanation`. Add at least two `Kind | Passage | Takeaway | Context` lines using Explicit, Strong inference, Disputed, Historical or Unestablished. Use Counterpoint for an explicit observation that challenges the main reading. Finish with `Objection | ...` and `Test | ...`. These passages are indexed automatically. Keep the text’s direct claims distinct from interpretations, especially when the authority of the book itself is disputed.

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
