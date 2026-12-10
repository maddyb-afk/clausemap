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

`scripts/run_sec_expansion.sh` runs discovery in three processes. Each waits at
least 0.4 seconds between its own requests, a combined ceiling of 7.5 requests per
second, and skips search hits that are not exhibits of the wanted type before
requesting their filing index.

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
- SHA-256 verification before a cached response is reused; and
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

## Rights note

The SEC FAQ states that public filing content is free to access and reuse. ClauseMap
nonetheless keeps complete third-party agreement text as local working data because
filed exhibits may contain third-party drafting and because a conservative public
repository does not need to bulk-republish source texts. This is a release policy,
not a legal conclusion about any particular document.
