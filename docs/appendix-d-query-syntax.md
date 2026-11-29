# Appendix D - Detection Query Syntax

[Guide home](../README.md) · [Previous: Appendix C - Glossary](./appendix-c-glossary.md) · [Chapter 07 part 2](./07-defensive-security-part-2-logs-siem-and-detection.md)

Side-by-side query examples for the detection described in chapter 07. Read the SPL clauses first, then compare the KQL version. The same logic appears in every SIEM; only the syntax changes.

---

## Same detection, Splunk and Sentinel

### Splunk (SPL) and Microsoft Sentinel (KQL)

The detection: **five or more failed logons from one source IP, followed by a successful logon from that same IP.**

Splunk (SPL):

```spl
index=wineventlog (EventCode=4625 OR EventCode=4624) earliest=-1h
| eval outcome=if(EventCode=4625,"fail","success")
| sort 0 + _time
| streamstats window=20 global=f count(eval(outcome="fail")) as fails_by_ip by src_ip
| where outcome="success" AND fails_by_ip >= 5
| table _time, src_ip, user, fails_by_ip
```

Clause by clause:

- `index=wineventlog` - restrict to the index holding Windows events. Always bound your search; an unbounded search over everything is how you time out a shared search head.
- `(EventCode=4625 OR EventCode=4624)` - only failed and successful logons. The parentheses matter: without them the `OR` splits the whole search.
- `earliest=-1h` - a bounded time window, which is what makes the search fast and the result meaningful.
- `eval outcome=...` - derive a single field so later stages do not have to test event codes.
- `sort 0 + _time` - order chronologically. `0` means "no limit on how many results to sort", which is essential: the default sort limit silently truncates.
- `streamstats window=20 global=f ... by src_ip` - walk the events in time order and, for each event, count the failures seen in the previous 20 events *for that source IP*. `global=f` makes the window apply per group rather than globally.
- `where outcome="success" AND fails_by_ip >= 5` - keep only the successes that arrived after at least five failures from the same IP. This is what enforces the *order*, which a simple `stats count` would not.

Microsoft Sentinel (KQL):

```kql
let fails = SecurityEvent
| where TimeGenerated > ago(1h)
| where EventID == 4625
| summarize failures = count(), last_fail = max(TimeGenerated)
    by IpAddress, TargetUserName
| where failures >= 5;
SecurityEvent
| where TimeGenerated > ago(1h)
| where EventID == 4624
| project success_time = TimeGenerated, IpAddress, TargetUserName
| join kind=inner fails on IpAddress, TargetUserName
| where success_time between (last_fail .. last_fail + 10m)
| project success_time, IpAddress, TargetUserName, failures
```

- `let fails = ...` - define a subquery once and reuse it. KQL evaluates it as a table.
- `where TimeGenerated > ago(1h)` - the same bounded window.
- `summarize ... by IpAddress, TargetUserName` - collapse failures into one row per source/user pair, with a count and the time of the last failure. Summarizing first is what keeps the join small.
- `join kind=inner fails on IpAddress, TargetUserName` - keep only successes that have a matching failure record for the same IP *and* user.
- `where success_time between (last_fail .. last_fail + 10m)` - the ordering constraint: the success must come after the last failure, within ten minutes. This is the KQL equivalent of the `streamstats` trick.
- `project` - return only the columns an analyst needs.

The two queries are not identical. The SPL window is the previous 20 events per source IP; the KQL window is ten minutes per IP and user pair. Tune both to your event volume. Both answer the same question and both have the same weakness: a legitimate user who mistypes a password five times and then succeeds will match. That is why the rule needs either a higher threshold, an exclusion for known service accounts, or enrichment that checks whether the source IP is internal.

---

## Further reading

- [Must Learn KQL](https://github.com/rod-trent/MustLearnKQL) by Rod Trent (MIT license): a 21-part KQL series with examples and an eBook. Part 20 covers a first Microsoft Sentinel analytics rule. Most parts cover general KQL rather than security detection, so use it for query syntax and pair it with the detection logic in this appendix.

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [Splunk SPL search reference](https://docs.splunk.com/Documentation/Splunk/latest/SearchReference)
- [Kusto Query Language (Microsoft Learn)](https://learn.microsoft.com/kusto/query/)

---

---

**Guide home:** [README](../README.md) · **Glossary:** [Appendix C](./appendix-c-glossary.md)
