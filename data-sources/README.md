# Janapada Sanchaya: sources and plan

## Files
- `archive-candidates.csv`: Internet Archive, Kannada Wikisource and Wikimedia Commons items to check, made by `scripts/harvest-archive.py`, which the GitHub Actions workflow `.github/workflows/harvest.yml` runs each Monday once it is on the default branch. It searches titles and subjects, so it holds false matches (dasa padagalu, a poet's own songs) and misses books whose titles say nothing about folk songs. Fill the `decision` column by hand. Running the script again keeps the `decision` column and any row no longer found.
- `songs/`: one file per book, made by `scripts/import-archive.py` from the Archive's OCR of each book whose `decision` starts with `import`. The songs go in unreviewed and the site loads every file here at each start. A book's file is never written again, so correct songs in it by hand; delete the file to have the next run make it afresh. Kannada Wikisource rows (`kind` is `wikisource`) go through `scripts/import-wikisource.py` instead, into `kn.wikisource.<page id>.json`. Their text is CC BY-SA (3.0 for the University of Mysore encyclopaedia, 4.0 for the rest), so each song links to its page and shows that licence. A decision of `import whole <kind>` keeps each poem in one piece. A word such as `ಭಾಷೆ:ಕೊಡವ` in a decision records the language or dialect of the songs, which each song then shows; songs in Kodava, Tulu, Havyaka or any other dialect or language of Karnataka are welcome.
- `ocr-survey.csv`: for each candidate book, whether the Archive has OCR for it and how many blocks read like songs, with one sample. Use it to choose which books to mark.
- `pilot-halligara.json`: 12 grinding songs from ಹಳ್ಳಿಗರ ಹಾಡುಗಳು, collected by ಬೆಟಗೇರಿ ಕೃಷ್ಣಶರ್ಮ, proofread against the scan.

## Load the pilot (Node 22.16 or newer)
    npm install && npm run build
    export SITE=janapada
    npm run add-vachanas -- data-sources/pilot-halligara.json data/janapada.sqlite3
    npm run add-kinds -- data/janapada.sqlite3
    npm start

## Kinds of song
`kinds.json` lists the kinds of folk song, in groups, each with its Kannada and English name, a short description and the sources it rests on. `left_out` says what was not added and why. The Docker image loads it at each start; `npm run add-kinds -- DATABASE` does the same by hand. A kind that is already there keeps what it has and only gets the fields it lacks. The group goes in `time_period` and the English name in `ankitha_naama`, so a song file's `poet` must be a kind's Kannada name exactly as written in `kinds.json`.

Songs of a book with no kind wait under ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು. `python3 -I scripts/sort-kinds.py data-sources/songs` gives a kind to those whose words name one (a refrain such as ಜೋ ಜೋ or ಕೋಲು ಕೋಲೆ, or a subject such as ಮಳೆರಾಯ or ತವರು) and leaves the rest waiting; the weekly harvest runs it. To sort a song by hand, change its `poet` in its file. At the next start `scripts/move-kinds.js` moves the song on the site to that kind, keeping its address, as long as its number and words still match.

## Marking a book for import
- `import`: its songs go under ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು until someone sorts them.
- `import ಸೋಬಾನೆ` (or another kind): its songs go under that kind, which must be written as in `kinds.json`.
- `import whole ಲಾವಣಿ`: each ballad is kept whole, for books that print the ballad's name at the top of its pages and the book's at the top of the others, as the Mysore University lavani books do. A ballad whose name heads only one page joins the one before it.
- A song file that is changed by hand, or taken out so the next run writes it again, replaces what the site has from that book once `scripts/clean-imports.js` runs under a new name in the `Dockerfile`. Songs someone has reviewed, noted or suggested a change to are kept.
- Mark only books whose words may be copied: public domain, an open licence, or the publisher's or family's permission. Note the permission in the CSV.
- The import keeps short-lined blocks the OCR read with confidence and drops prose, notes and garbled text. A long ballad comes in as one block per stanza, and some prose can still slip through, so each song needs a look before it is marked reviewed.
- Old Digital Library of India scans have no OCR on the Archive. The weekly run reads up to 2 such marked books with Tesseract's Kannada model, which is less accurate than the Archive's OCR.

## What goes in
- The words of traditional songs, each with book, page and scan link. Who sang or collected it, and the district, when the source says.
- Not the collector's introductions, notes or glosses unless their licence allows it.
- Not songs by a known composer.
- Recordings and videos: link to them. A traditional song does not make a recording of it free to copy.

## Work still to do
1. Mark each candidate in the CSV: folk song book, not one, or unsure.
2. Extract songs book by book: OCR (re-OCR where the Archive text is poor), split into songs, proofread against the page, load with `reviewed = 0`.
3. Find the same song across books and keep the variants together, each with its own source.
4. Add fields for district, singer and variants; the pilot uses the kind of song in place of an author.
5. Other places to look: Kannada University Hampi and Karnataka Janapada Academy publications, and recordings elsewhere, such as YouTube. None of these has been surveyed yet.
