# Notion Export Verified PDF

This agent skill turns Notion links into internal PDF links and checks the exported document against the original. Clicking `ISS-42`, for example, takes you directly to the corresponding table row within the PDF instead of opening Notion.

## Usage

I tested this directly in ChatGPT Work with the [Notion app](https://chatgpt.com/plugins/notion). It should also work with a local agent connected to [Notion MCP](https://developers.notion.com/guides/mcp/overview), though I haven't tried that setup yet.

For local Codex, clone the repo into your skills directory and install PyMuPDF with Python 3.11+.

```bash
git clone https://github.com/coldquite/notion-export-verified-pdf.git \
  ~/.codex/skills/notion-export-verified-pdf
python -m pip install "PyMuPDF>=1.26.6,<2"
```

Give the agent access to your Notion page and try one of these prompts.

> Use `$notion-export-verified-pdf` to export this Notion page to PDF. Go through the document first and suggest a consistent identifier scheme for the things that are referenced throughout the document.

If your document already has IDs, you can skip that step.

> Export this page to PDF using A3. Make the internal references work offline and check that all the tables and screenshots made it into the PDF.

Here's the one I ended up using most often.

> I've changed a few things in Notion. Regenerate the PDF using the previous version as a reference and update all the links.

You can also provide an existing PDF or ZIP archive exported from Notion if your agent doesn't have access to the export UI.

## The problem

I spent the better part of a semester working on a university project that we documented entirely in Notion.

By the end of it, we had a 144-page document with 42 tables, 137 images and a fairly ridiculous number of cross-references between different parts of the document.

Then we had to submit the whole thing as a PDF. That's where things got a bit annoying.

When I exported the page, a lot of links to other parts of the same document still opened Notion.

So you have a PDF, you click on a reference to something that's literally 15 pages below, and your browser opens Notion. Which is particularly useful when the person reading the PDF doesn't have access to your workspace.

Then there are things that are difficult to link to in Notion in the first place.

Say you have a table of issues you've identified during usability testing.

| ID | Description | Severity |
|---|---|---|
| ISS-01 | Missing feedback after saving | Low |
| ISS-02 | Unclear navigation | Medium |
| … | … | … |
| ISS-42 | Incorrect validation of user input | High |
| … | … | … |
| ISS-59 | Inconsistent button labels | Low |

Somewhere else in the document, you're describing a change that addresses `ISS-42`.

You can link to the table. If you're using a database, you can also link to the page representing that particular entry. Linking directly to a specific cell in the table is a different story.

In our case, we were using regular tables, some of which spanned multiple pages. We ended up linking individual issues to the table containing them and relying on the reader to find the corresponding row.

This gets old pretty quickly.

For reference, the last PDF I exported from Notion had 1,524 links pointing back to the same Notion page it was exported from.

## What this does

1. Go through the document and figure out how individual pieces of information relate to each other.
2. Identify existing IDs and references, and suggest missing ones where it makes sense.
3. Export the document using Notion's built-in PDF export.
4. Go through the resulting PDF and replace references with internal links to their actual destinations.
5. Check the resulting document against the original.

The same idea works for requirements, test scenarios, observations and figures. Sometimes the PDF link can be more precise than the original link in Notion.

For example, if a particular finding references a testing protocol and there's enough context to identify the exact response that led to that finding, the link can point directly to that response.

## Identifiers

I tend to use identifiers throughout larger documents because they make referencing things considerably easier.

For example:

```text
REQ-01     Requirement
T-01       Test scenario
TEST-01    Individual testing protocol
ISS-01     Identified issue
FIX-01     Proposed change
```

The skill doesn't require you to follow any particular naming convention.

If you already have one, it should pick it up. If you don't, you can ask it to go through the document and suggest one based on its contents.

You can also have it apply the identifiers and cross-references directly in Notion before exporting the document.

Existing identifiers should remain stable across revisions, even if you move things around.

## PDF export

I originally tried generating the entire PDF from the contents of the Notion page.

It worked, sort of. The formatting was different, some of the tables looked weird and a bunch of screenshots ended up being links to Notion instead of actual images.

Turns out it's considerably easier to let Notion generate the PDF and modify the resulting file afterwards.

Most of the work is done by manipulating PDF link annotations, so the original layout, fonts, images and tables can be preserved.

The skill also includes instructions for checking a few things that have caused me problems in the past:

- Tables getting cut off or extending beyond the page margins.
- Missing rows and cells.
- Images being exported as links.
- References pointing to the wrong section.
- Video links losing their timestamps.
- Links still pointing to their old destinations after the document has been updated.
- The exported PDF having a different paper size than expected.

That last one actually happened.

## How it works

The agent matches each reference to a location in the exported PDF. The bundled [Python script](scripts/pdf_check.py) updates the links, reopens the file and checks that the pages still look the same.

<details>
<summary>Run the offline example or inspect a PDF</summary>

There's a small self-contained example that doesn't require access to Notion.

```bash
cd ~/.codex/skills/notion-export-verified-pdf
python examples/demo.py
```

It generates a two-page document containing a reference to `REQ-001` on the first page and its definition on the second.

Open `demo/linked.pdf` and click on the reference.

You can also inspect an existing PDF independently of the agent.

```bash
python scripts/pdf_check.py inspect document.pdf
```

The format used to describe link replacements is documented [here](references/export-and-verification.md).

</details>

## Limitations

If you're working from a PDF alone, the agent can check the links and layout, but it can't tell whether a row or screenshot is missing from the original export.

Sometimes Notion decides that HTML is a perfectly reasonable response to a request for a PDF. If that happens, export the PDF manually and attach it to the conversation.

The verification script can tell you whether a link points to a valid location in the document. Figuring out whether that's actually the location you intended still requires understanding the document.

There's also only so much you can do about a table that's wider than the paper you're trying to print it on.

If you run into something I haven't accounted for, feel free to open an issue.
