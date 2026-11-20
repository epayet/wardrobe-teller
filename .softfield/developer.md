# The developers' notes

What the lead learned about developing in this project, for the developers: worked examples
first, then at most 15 numbered notes (Softfield's `runner/instructions/lead.md`, "Developers' notes").

## Worked examples
- (The lead adds one per kind of ticket, a file in this repo to copy.)

## Notes
1. Copy each Done when line's values into a test, word for word, before you write the code, and never change an expected value to match what your code gives. In m2-01 the tests said the 20 Nov rain step changes `[]` and "feels like 4 to 9°C" where the Done when said `["Bring: + A small umbrella, just in case"]` and "4 and 9°C", so wrong code passed its own tests.
