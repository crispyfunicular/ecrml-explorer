"""
Download the corpus: evaluation reports of the European Charter for
Regional or Minority Languages (ECRML), in English.

Source: HUDOC-ECRML, the official database of the Council of Europe
        https://hudoc.ecrml.coe.int

One "document" in our corpus = one paragraph of a report.
The result is saved in data/ecrml_corpus.jsonl (one JSON object per line).

Run with:  python download_corpus.py   (takes about 20 minutes)
"""

import json
import os
import re
import time
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

# ---------- Settings ----------

BASE_URL = "https://hudoc.ecrml.coe.int"
OUTPUT_FILE = "data/ecrml_corpus.jsonl"

# We skip paragraphs shorter than this (titles, table cells, footers...)
MIN_WORDS = 30

# The columns of the verdict tables (reports since 2019)
VERDICTS = ["fulfilled", "partly fulfilled", "formally fulfilled",
            "not fulfilled", "no conclusion"]

# The symbols in the verdict tables: change since the previous report
TRENDS = {"↗": "improvement", "↙": "deterioration", "↘": "deterioration",
          "=": "no change", "x": "first evaluation"}

# We wait a little between two requests, to be polite with the server
PAUSE = 0.5

# A report is split into sections. We keep the executive summary ("SUM")
# and chapters 1 to 4. We skip "COM": the comments of the national
# authorities, which are not written by the Committee of Experts.
KEPT_SECTIONS = ["SUM", "1", "2", "3", "4"]

# The metadata fields we ask the database for
FIELDS = ("ecrmldocumentid,ecrmlsectionid,ecrmlsectionnumber,ecrmlsectiontype,"
          "ecrmldocumenttitle,ecrmldocumenttype,ecrmlstate,ecrmllanguage,"
          "ecrmlcycle,ecrmladoptiondate")

# We say who we are to the server
HEADERS = {"User-Agent": "student-nlp-project (python-requests)"}


def fetch(path, params):
    """Send a request to the database. If it fails, wait and try again (10 tries)."""
    for attempt in range(10):
        try:
            return requests.get(BASE_URL + path, params=params,
                                headers=HEADERS, timeout=60)
        except requests.exceptions.RequestException:
            print("Request failed, trying again in 30 seconds...")
            time.sleep(30)
    raise SystemExit("The server does not answer. Try again later.")


def get_sections():
    """Ask the database for the list of all sections, with their metadata."""
    sections = []
    start = 0
    while True:
        # The database gives the results page by page (500 at a time)
        params = {
            "query": "contentsitename:ECRML",
            "select": FIELDS,
            "sort": "",
            "start": start,
            "length": 500,
        }
        response = fetch("/app/query/results", params)
        results = response.json()["results"]
        if len(results) == 0:
            break  # no more pages
        for result in results:
            sections.append(result["columns"])
        start += 500
        time.sleep(PAUSE)
    return sections


def get_section(document_id, section_number):
    """Download one section of a report and return its HTML, ready to read."""
    params = {
        "library": "ECRML",
        "id": document_id,
        "sectionnumber": section_number,
    }
    response = fetch("/app/conversion/docx/section/html/body", params)
    return BeautifulSoup(response.text, "html.parser")


def clean(text):
    """Replace all spaces / line breaks by a single space."""
    return " ".join(text.split())


def get_verdicts(soup):
    """Read the verdict tables of a section and return one dictionary per row.

    Since the 5th monitoring cycle (2019), the reports give their verdicts in
    tables: one table per language, one row per undertaking, and one column per
    verdict ("fulfilled", "partly fulfilled"...). The cell of the verdict
    contains a symbol that compares it with the previous report.
    The tables are removed from the HTML afterwards, so that get_paragraphs()
    does not read their cells again.
    """
    verdicts = []
    for table in soup.find_all("table"):
        columns = None   # position of each verdict column, read in the header
        language = ""
        for row in table.find_all("tr"):
            cells = [clean(cell.get_text()) for cell in row.find_all(["td", "th"])]
            lower = [cell.lower() for cell in cells]

            # Header row: "Article | Undertakings of Sweden concerning Finnish | fulfilled | ..."
            if "fulfilled" in lower and "not fulfilled" in lower:
                columns = {}
                for verdict in VERDICTS:
                    if verdict in lower:
                        columns[verdict] = lower.index(verdict)
                match = re.search(r"concerning (.+)", cells[1])
                if match:
                    # Remove the footnote number at the end: "Finnish[1]" -> "Finnish"
                    language = re.sub(r"\s*\[?\d+\]?$", "", match.group(1))
                continue

            # Rows of an undertaking start with its number, e.g. "8.1.aiii".
            # We skip the other rows (titles like "Art. 8 - Education", empty rows).
            if columns is None or len(cells) < 3 or not re.match(r"\d", cells[0]):
                continue

            # Find the verdict column that is not empty
            for verdict, position in columns.items():
                if position < len(cells) and cells[position]:
                    # The symbol is the first character of the cell: the rest
                    # can be a footnote number ("=[4]") or a typo ("==")
                    symbol = cells[position][0]
                    verdicts.append({
                        "article": cells[0],
                        "undertaking": cells[1],
                        "language": language,
                        "verdict": verdict,
                        "trend": TRENDS.get(symbol, symbol),
                    })
                    break  # only one verdict per row

        if columns is not None:
            table.decompose()  # remove the verdict table from the HTML
    return verdicts


def get_paragraphs(soup):
    """Return the paragraphs of a section as a list of (text, article) pairs.

    In the older reports, the Committee of Experts comments on the Charter
    article by article, under short headings: "Article 10 - Administrative
    authorities and public services", then "Paragraph 2". These headings are
    too short to be kept as documents, but we remember the last one, so that
    each paragraph gets the article it is about (e.g. "10.2").
    A numbered heading ("2.3.2. The Finnish language") starts a new part of
    the report: we forget the article, which does not apply any more.
    The recent reports have no such headings: their paragraphs get "".
    """
    paragraphs = []
    article = ""     # the last "Article ..." heading
    paragraph = ""   # the last "Paragraph ..." heading under this article
    # In the HTML, a paragraph is a <p> tag or a <li> tag (numbered list).
    # Some reports also put their headings in <h1>...<h6> tags.
    for tag in soup.find_all(["p", "li", "h1", "h2", "h3", "h4", "h5", "h6"]):
        # Skip a tag that contains other paragraphs (we would get the text twice)
        if tag.find(["p", "li"]):
            continue
        text = clean(tag.get_text())

        # Headings are short lines. We only look at short lines, so that a
        # sentence like "Article 15 of the Charter requires..." is not a heading.
        if len(text.split()) < 15:
            # "Article 8 - Education", "Article 7, paragraph 1.a (see...)"
            match = re.match(r"Article\s+(\d+)(?:,\s*paragraph\s+(\d+))?", text)
            if match:
                article = match.group(1)
                paragraph = match.group(2) or ""
                continue
            # "Paragraph 2" (sometimes written "Paragraph2", or with a quote)
            match = re.match(r'"?Paragraph\s*(\d+)\s*$', text)
            if match:
                paragraph = match.group(1)
                continue
            # "2.3.2. The Finnish language": a new part of the report
            if re.match(r"\d+(\.\d+)+\.?\s+[A-Z]", text):
                article = ""
                paragraph = ""
                continue

        # A <h...> tag is never a paragraph of the corpus
        if tag.name.startswith("h"):
            continue
        # Skip footnotes: they start with "[1]", "[2]"...
        if text.startswith("["):
            continue
        # Skip short lines
        if len(text.split()) < MIN_WORDS:
            continue
        if article and paragraph:
            paragraphs.append((text, f"{article}.{paragraph}"))
        else:
            paragraphs.append((text, article))
    return paragraphs


# ---------- Main program ----------

os.makedirs("data", exist_ok=True)

all_sections = get_sections()
print(f"Found {len(all_sections)} sections in the database")

# Keep only: English + evaluation reports ("ER") + the sections we want
sections = []
for section in all_sections:
    if (section["ecrmllanguage"] == "ENG"
            and section["ecrmldocumenttype"] == "ER"
            and section["ecrmlsectiontype"] in KEPT_SECTIONS):
        sections.append(section)
print(f"Keeping {len(sections)} sections of English evaluation reports")

# A few sections have no country code in the database (for example one
# section of the third report on Hungary). We take the code from the other
# sections of the same report.
country_of_report = {}
for section in sections:
    if section["ecrmlstate"]:
        country_of_report[section["ecrmldocumentid"]] = section["ecrmlstate"]

# The same text can appear in many reports (for example a quote of the
# Charter). We remember the texts we have already saved, to keep each one once.
seen_texts = set()

n_paragraphs = 0
n_verdicts = 0
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    for i, section in enumerate(sections):
        document_id = section["ecrmldocumentid"]
        country = section["ecrmlstate"] or country_of_report.get(document_id, "")
        section_number = int(section["ecrmlsectionnumber"])  # "0002" -> 2

        soup = get_section(document_id, section_number)
        verdicts = get_verdicts(soup)      # first the tables (they are removed)...
        paragraphs = get_paragraphs(soup)  # ...then the normal paragraphs

        # The date looks like "2026-03-25T00:00:00": the year is the first 4
        # characters. "0001" means that the date is missing in the database.
        year = section["ecrmladoptiondate"][:4]
        if year == "0001":
            year = ""

        # The information shared by all the documents of this section
        metadata = {
            "country": country,                      # ISO code, e.g. "NOR"
            "cycle": section["ecrmlcycle"],          # monitoring cycle, e.g. "9"
            "year": year,                            # year of adoption
            "section": section["ecrmlsectiontype"],  # "SUM", "1", "2", "3" or "4"
            "report_title": section["ecrmldocumenttitle"],
            # quote() replaces the spaces of the id by "%20" (valid in a URL)
            "source_url": BASE_URL + "/eng?i=" + quote(section["ecrmlsectionid"]),
        }

        # One document per paragraph. The verdict fields stay empty, except the
        # article, read in the headings of the report (empty if there is none).
        for j, (text, article) in enumerate(paragraphs):
            if text in seen_texts:
                continue  # duplicate: skip it
            seen_texts.add(text)
            n_paragraphs += 1
            row = {"doc_id": f"{document_id}_s{section_number}_p{j}",
                   "type": "paragraph", **metadata,
                   "language": "", "article": article, "undertaking": "",
                   "verdict": "", "trend": "",
                   "text": text}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

        # One document per row of a verdict table. We also write the verdict
        # as a sentence in "text", so that it can be searched like a paragraph.
        for j, v in enumerate(verdicts):
            text = (f"{section['ecrmldocumenttitle']}, {v['language']}, "
                    f"article {v['article']} ({v['undertaking']}): the Committee "
                    f"of Experts considers this undertaking {v['verdict']} "
                    f"(change since the previous report: {v['trend']}).")
            if text in seen_texts:
                continue  # duplicate: skip it
            seen_texts.add(text)
            n_verdicts += 1
            row = {"doc_id": f"{document_id}_s{section_number}_v{j}",
                   "type": "verdict", **metadata, **v,
                   "text": text}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

        print(f"[{i + 1}/{len(sections)}] {document_id} section {section_number}: "
              f"{len(paragraphs)} paragraphs, {len(verdicts)} verdicts")
        time.sleep(PAUSE)

print(f"Saved {n_paragraphs} paragraphs and {n_verdicts} verdicts in {OUTPUT_FILE}")
