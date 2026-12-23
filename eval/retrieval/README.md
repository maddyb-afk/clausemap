# Automatic search check

This checks whether the candidate search finds passages for every point in a client's
position, and whether it still does when the same position is put in different words.
It is a regression check. It does not measure whether a lawyer would find the passages
useful; that is what `eval/review/` is for.

`probes.v1.json` holds seven fictional matters, one per clause type. Each gives the same
instructions twice, once in contract language and once in plainer words, and a text
pattern for each point. `scripts/check_retrieval.py` counts, over both wordings:

- points for which at least one candidate matches the pattern;
- points with two or more;
- how many candidates the two wordings have in common.

| | v5, 12 passages | v5, 24 passages | v6, 12 passages | v6, 24 passages |
| --- | --- | --- | --- | --- |
| Limitation of liability: points matched | 6 of 10 | 7 of 10 | 8 of 10 | 10 of 10 |
| Six other clause types: points matched | 54 of 58 | 57 of 58 | 57 of 58 | 58 of 58 |
| Six other clause types: two or more | 49 of 58 | 55 of 58 | 48 of 58 | 58 of 58 |
| Limitation of liability: shared between wordings | 50% | 58% | 75% | 79% |
| Six other clause types: shared between wordings | 31% | 36% | 46% | 52% |

v5's default was 12 passages and v6's is 24. Full results are in the JSON files here.

## How far to trust this

- The probes were written before the v6 search, but by the same AI assistant, and the
  results on all seven matters were seen between three rounds of adjustment. None of them
  is an untouched test.
- A pattern match does not mean the passage helps. It may refuse the point it mentions.
- For the six other clause types, v5 already found nearly everything. The clear gains
  there are steadier results when the instructions are reworded and more than one passage
  per point. Much of the second gain comes from reading 24 passages instead of 12.

## Run it

```bash
clausemap build
python scripts/check_retrieval.py --pool 24
# an earlier version, from its own checkout and index:
python scripts/check_retrieval.py --root ../clausemap-v5 --pool 12
```
