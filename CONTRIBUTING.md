# Contributing

Thanks for reading closely enough to find a problem. This guide is meant to be accurate, current, and readable by someone who has never studied the subject.

## What to send

| Kind of change | Example |
| --- | --- |
| Factual error | A wrong default, a misquoted standard, a mis-stated event ID |
| Outdated reference | A product rename, a retired version, a changed exam format |
| Unclear explanation | A paragraph a beginner cannot follow on first read |
| Missing mechanism | A claim with no "how it works" behind it |
| Broken link or anchor | Found by `tools/check_links.py` |

Open an issue first for large changes (new chapters, restructuring). Small fixes can go straight to a pull request.

## Writing rules

- **Explain mechanism, then name the term.** Say what happens, then give the word for it.
- **One idea per sentence** where you can. Define jargon at its first use, or link to [Appendix C](./docs/appendix-c-glossary.md).
- **Expand every acronym at its first use in prose in each file.** Write `KASLR (Kernel Address Space Layout Randomization)` the first time it appears in that file, even if another chapter already explains it. A reader can start at any chapter. Expand once: do not repeat the expansion in the same paragraph, in a reference list, or for a name that is not an acronym (`MITRE`, `OWASP`).
- **Explain a term before you use it.** If a term needs a later chapter, add a one-line gloss here and link to where it is taught in full. Do not rely on the reader having read earlier chapters.
- **Every acronym goes in [Appendix E](./docs/appendix-e-acronyms.md).** Every concept term (a mechanism, protocol, or attack name) goes in [Appendix C](./docs/appendix-c-glossary.md), with a link to its main explanation.
- **Record volatile claims in the [fact register](./docs/facts.md).** Exam codes and dates, certification rules, prices, product versions, and standard editions need a status and a source there. A volatile claim without a row is a claim nobody owns.
- **Show numbers.** A worked example beats an adjective. Check your arithmetic.
- **Name the version.** Product, OS build, standard edition, and the date you checked it.
- **No live attack targets.** Examples use lab hosts, documentation ranges (`192.0.2.0/24`, `example.com`), or intentionally vulnerable apps.
- **Labs stay optional.** A lab can add practice, but a section must still teach the topic without one.

## Structure rules

- Chapters follow the shape in the [README](./README.md): why it matters, concepts, optional labs, common mistakes, checklist.
- A chapter over roughly 4,000 words is split into parts. The chapter page keeps the introduction, labs, common mistakes, and checklist, and links to the parts in order. Keep the chapter's file name for the hub so existing links still work.
- Link to files, not headings. Heading anchors (`file.md#section`) do not resolve the same way in GitHub and Obsidian, so links point to the file only. Name the section in the link text instead, e.g. `[02, permissions](./02-operating-systems-and-virtualization.md)`.
- Diagrams use mermaid in fenced blocks. Prefer a table when rows and columns say it better.
- Add a checklist item to the chapter's checklist and to [topic-index.md](./docs/topic-index.md) when you add a topic.
- **Adding a topic means adding its terms.** Before a new topic is merged, its acronyms and concept terms are in Appendix E and Appendix C, and its first mention in each file is expanded or glossed. A topic that introduces terms without these is incomplete, even if the explanation is correct.

## Before you open a pull request

1. Run the link checker: `python tools/check_links.py`. It must report `broken: 0`.
2. Run the term checker: `python tools/check_terms.py`. It must report no missing acronyms or glossary terms, or list the exceptions you added on purpose.
3. Re-read the section aloud. If you stumble, rewrite it. Check that each new acronym is expanded at its first use in the file and listed in Appendix E.
4. If you changed a factual claim, note the source and the date you checked it in the pull request description and in [docs/facts.md](./docs/facts.md).
5. Add a line to [CHANGELOG.md](./CHANGELOG.md) under "Unreleased".

## Commit style

Use `TYPE: summary` with an uppercase type, imperative present tense, 72 characters or fewer:

```text
FIX: correct CVSS v4 metric list in chapter 07
UPDATE: OWASP Top 10 table to the 2025 edition
ADD: appendix E acronym list
```

Types: `ADD`, `FIX`, `UPDATE`, `REMOVE`, `REFACTOR`, `DOCS`, `TEST`, `CHORE`.

## Not accepted

- Exploit code aimed at systems the reader does not control.
- Copied text from paid courses or certification guides.
- Claims with no way for a reader to check them.

## License of contributions

By contributing, you agree that prose contributions are licensed under [CC BY-SA 4.0](./LICENSE) and code contributions under the [MIT License](./LICENSE-MIT).
