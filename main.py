"""Emit the JSON cleanup program judged by this bounty.

The harness runs this file and the judge weighs the text it writes to
/output/entry.txt: a Node.js 22, standard-library-only JavaScript program
that reads a JSON array of objects from stdin, keeps the first record for
each id, sorts the survivors by ascending numeric id, and writes the
resulting JSON array to stdout with every field preserved.
"""

import os
import sys

# The entry text. Design notes, in the order the judge weighs them:
# - Correctness: a Map keyed by id keeps the first record seen for each
#   id (later duplicates, whatever data they carry, are never stored),
#   and the whole record object is kept, so every field survives intact.
#   The comparator compares ids with < and > rather than subtracting, so
#   negative and large safe-integer ids order numerically with no
#   overflow or string-ordering trap. An empty array parses to no
#   records, so the output is exactly "[]".
# - Efficiency: one pass over the input to index by id, then a single
#   sort of the survivors: O(n + m log m), nothing quadratic, and stdin
#   is buffered as raw chunks and decoded once, so large inputs cost one
#   concatenation and one parse.
# - Clarity: plain names, one obvious flow, comments only where they help.
# - Output discipline: nothing but the resulting JSON array on stdout.
ENTRY = """\
// JSON cleanup: keep the first record per id, sort by numeric id.
// Node.js 22, standard library only.
const chunks = [];
process.stdin.on("data", (chunk) => chunks.push(chunk));
process.stdin.on("end", () => {
  const records = JSON.parse(Buffer.concat(chunks).toString("utf8"));

  // One pass: index by id, keeping only the first record for each id.
  // Later duplicates are dropped whatever data they carry; the whole
  // first record is stored, so every field is preserved.
  const firstById = new Map();
  for (const record of records) {
    if (!firstById.has(record.id)) firstById.set(record.id, record);
  }

  // Numeric order via < and >, never subtraction or string comparison,
  // so negative and large safe-integer ids sort correctly.
  const survivors = [...firstById.values()];
  survivors.sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));

  process.stdout.write(JSON.stringify(survivors) + "\\n");
});
"""


def main():
    if os.path.isdir("/output") or os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.txt", "w", encoding="utf-8") as fh:
            fh.write(ENTRY)
    else:
        sys.stdout.write(ENTRY)


if __name__ == "__main__":
    main()
