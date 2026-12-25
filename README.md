# CineFlix | Topic 6 | SE-2505

Anuar Tursynbekov, Zhanaiym Sadyk, Bissenbek Ayaulym

The PDF describes design assumptions, not production measurements. See docs/a3 for the conceptual ERD and MongoDB CRD. Each Extended JSON file represents one document.

## Local demo
Run mongosh from the repository root with a local server running. Use a fresh disposable database. The guard prevents a second import into the same database.

```js
use cineflix_a3_demo
if (db.getCollectionNames().length) throw Error("Choose an empty demo database")
for (const n of ["users","titles","watch_history","ratings"]) {
  db[n].insertOne(EJSON.parse(fs.readFileSync("data/samples/"+n+".json","utf8")))
}
load("queries.js")
```

Expected: Standard, Winter in Almaty, then modifiedCount 1. Repeating the same checkpoint matches zero records. The dates are fixed to reproduce the access decision.

## Regenerate
Install PyMuPDF 1.28.2 and run python build.py from this directory. This overwrites generated examples, queries, diagrams and PDF. Make revisions in build.py first. The contact sheet is written to the parent directory.
