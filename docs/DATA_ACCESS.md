# Data access policy

## SEC EDGAR policy check

- **Policy checked:** 2026-12-10 (previously 2026-09-20; the fair-access wording was unchanged)
- **Official developer page:** https://www.sec.gov/about/developer-resources
- **Official rate-control announcement:** https://www.sec.gov/filergroup/announcements-old/new-rate-control-limits
- **Official developer/user-agent FAQ:** https://www.sec.gov/about/webmaster-frequently-asked-questions
- **Official EDGAR API page:** https://www.sec.gov/search-filings/edgar-application-programming-interfaces

At the check date, the SEC developer page asked automated users to identify their
tools, download only what they need, moderate request rates, and stay at or below a
total of 10 requests per second. ClauseMap's existing scripts use a single-process
default delay of 0.25 seconds between SEC requests (a maximum configured pace of four
requests per second, excluding network time).

`scripts/run_sec_expansion.sh` runs discovery in several processes (`WORKERS`, six
by default). Each waits `WORKERS / 9` seconds between its own requests, a combined
ceiling of 9 requests per second however many processes run, and the script refuses
a setting that could exceed 10. Each process skips search hits that are not exhibits
of the wanted type before requesting their filing index. A request that times out
is retried after a pause, and after three failures in a row (gateway errors,
timeouts, or a refusal for going too fast) a process waits a minute, then longer,
before trying again.

In practice the run is far below the ceiling. Measured during the second
2026-12-10 run, three processes made between one and three requests a second,
because each waits for the SEC's answer before sending the next; around the opening
of the US market the SEC answered so slowly that this fell below one request every five seconds. The
second run downloaded about 8 GB in one evening; check any data allowance before a
run of that size.

The 2026-12-10 run made its requests in about 70 minutes, recorded 23 skipped filings
(gateway errors, one timeout and three exhibits over the 10 MB safety limit) and no
rate-limit refusals.

The SEC policy can change. The official SEC pages above were rechecked immediately
before the 2026-09-20 and 2026-12-10 expansion runs. Recheck them before each later material collection
run and update the date and implementation if required.

## Identity and contact

The SEC `User-Agent` must come from user configuration and include an identifying
project or organization name and contact email. Personal contact information must
never be committed, written to ordinary logs, or embedded as a source-code default.
The scripts accept it through `--user-agent`, `--sec-user-agent`, or the local
`CLAUSEMAP_SEC_USER_AGENT` environment variable. `DEALBRIEF_SEC_USER_AGENT` remains a
temporary compatibility alias. No configured identity is written into source files,
cache metadata, manifests, or ordinary logs.

## Implemented controls

The collector and discovery script now provide:

- one shared conservative rate limiter for every SEC request;
- bounded retries with exponential backoff for transient failures;
- clear, provenance-rich error logs;
- a verified local download cache that prevents unnecessary repeat requests;
- SHA-256 verification before a cached response is reused;
- manifest verification linking each downloaded response to its recorded hash; and
- reuse of an existing successful local document unless an explicit refresh is requested.

`scripts/collect.py --offline` and `scripts/audit_sec_candidates.py` read only that
cache. They make no network request and need no identity, so screening rules and
the text extractor can be changed and re-applied without downloading anything again.

Raw responses and hash sidecars are stored under the Git-ignored `corpus/cache/`
directory. A corrupted or incomplete cache entry is rejected rather than silently
used. Both discovery and collection share the same implementation. The default
0.25-second SEC delay remains a conservative four-request-per-second configured pace,
excluding network time.

## SEBI (India) policy check

- **Policy checked:** 2026-12-10
- **Robots file:** https://www.sebi.gov.in/robots.txt (allows everything except the
  site's script and style folders)
- **Website policy:** https://www.sebi.gov.in/website-policy.html

SEBI is not an Indian EDGAR. Companies do not file their contracts with it, so its
website holds prospectuses, orders and circulars, not agreements. The exception is
the small set of standard agreements SEBI itself prescribes, each published as an
annexure to a circular. `scripts/discover_sebi_agreements.py` finds those through
the site's own title search of circulars, with a generic client name, one request a
second, and no personal identity. The 2026-12-10 run considered 87 circulars and
kept 9.

**Deliberately not collected.** Under SEBI's issue rules a company going public
must let investors inspect its material contracts online. Those contracts (offer,
registrar, escrow, underwriting and shareholders' agreements, among others) sit on
each company's own website, usually only while the offer is open, behind a
click-through disclaimer. The disclaimer checked on 2026-12-10 limited the material
to residents of India, for the visitor's own use, and forbade copying or
redistribution. The files can be reached without clicking through, but collecting
them would mean accepting those terms on someone's behalf and then acting against
them. ClauseMap does not do this.

## Reuse terms by source

What each source says about reuse, as checked on the dates above. This is a record
of the publishers' stated terms, not a legal conclusion about any document.

| Source | Publisher's stated terms | In the repository? |
|---|---|---|
| SEC EDGAR exhibits | The SEC's webmaster FAQ says public filing content is free to access and reuse. The SEC does not own the agreements; their authors do. Filed agreements have been republished for years by commercial databases and by open research datasets, one of which states that it makes no representation about the status of the underlying contracts. | Yes, with source URL and filing identifiers for every document |
| Published online terms (31) | Each is a company's own web page under that company's copyright. No reuse licence was checked page by page. | No. Listed by link; text kept on the local computer only |
| SEBI standard agreements (9) | SEBI's website policy allows its material to be reproduced free of charge after asking permission by email, accurately and with the source acknowledged. | No. Kept on the local computer only, until permission is asked for and given |

The maintainer decided this on 2026-12-10. It is enforced by `.gitignore`, which
admits only files named as SEC exhibits into `corpus/documents/`, and recorded for
each document in the `rights_redistribution_status` column of `corpus/manifest.csv`.

### Publishing

The maintainer's working repository is not published as it stands. The online terms
were part of it up to `v3`, so they remain in its history behind the `v1`, `v2` and
`v3` tags. On 2026-12-10 the maintainer decided to keep that history intact and never
to publish those texts.

The public repository is made by `scripts/make_public_copy.sh DESTINATION`. It
copies main and the tags, removes every agreement text that is not an SEC exhibit
from every version of the copy, checks that none is left, and installs the guard
below. The copy is what is pushed, so its commits have different identifiers from
the working repository's. Running the script again gives the same commits, so a
later version can be pushed on top. On 2026-12-11 every version of the copy was
compared with the original: identical apart from the 31 texts and the review sheet's excerpts of
them, with author names, dates and messages unchanged. The copy's commits can carry
a GitHub no-reply address in place of the working computer's own (`PUBLIC_EMAIL`).

Short quotations from online terms do remain in the public copy, each with its
source: the three passages the assignment demo quotes, and the two-sentence clause
that one evaluation case (`dev-renewal-001`) is built on.

A guard stops the working repository's history being pushed by mistake. Git runs
`scripts/hooks/pre-push` before every push and refuses if any commit being sent adds
or changes a text in `corpus/documents/` that is not named as an SEC exhibit. A new
clone needs it installed:

```
cp scripts/hooks/pre-push .git/hooks/pre-push && chmod +x .git/hooks/pre-push
```
