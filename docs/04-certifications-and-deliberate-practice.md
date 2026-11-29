# 04 - Certifications & Deliberate Practice

[Previous: 03 Networking Knowledge](./03-networking-knowledge.md) · [Guide home](../README.md) · [Next: 05 Security Foundations](./05-security-foundations.md)

> Topics: **Certifications**, **CTFs (Capture the Flag)**

This is a **parallel track**. Start it whenever you like, but never let it replace labs. A certificate proves you passed a test; a writeup proves you did the work.

---

## Why it matters

Certifications help you get past HR filters and provide a structured syllabus. CTFs and labs build the actual skill. The best candidates have both - and can talk about what they did in a lab for ten minutes without notes.

Consider how a security hire actually happens. A posting draws a few hundred applications. A recruiter screens them against keywords in ninety seconds each. A hiring manager reads maybe fifteen. Then a technical interview, where almost nobody asks what an acronym stands for - they ask what you built and what broke.

A certification lives almost entirely in the first stage. It is a cheap, standardized signal that you will study a defined body of knowledge and can pass a proctored exam. That matters when a recruiter has ninety seconds. It says much less about the interview.

So: **a certification buys attention; evidence buys the offer.**

---

<a id="beginner-certifications"></a>

## 1. Beginner certifications

### What a certification measures, and what it does not

A certification is a vendor's statement that on a specific date you passed an exam covering a defined body of knowledge. That is the entire claim - a snapshot, not a license.

It measures **vocabulary and breadth** (you can place a concept in the right part of the stack), **exam technique** (you can eliminate distractors under time pressure), and **follow-through** (you finished a syllabus). That last one carries real weight for career changers with no security work history. It also satisfies **compliance**: some roles require a named credential because a contract or regulation says so, and Security+ is a common baseline in US government and defense-contractor work.

It does not measure whether you can investigate a real alert at 2 a.m. with incomplete logs, or depth in any one area - a multiple-choice exam cannot tell whether your SQL injection payload actually worked. It does not measure writing, which is most of what the job produces. And it is not currency; a certificate from three years ago may describe a product that has changed twice since.

### HR filter versus technical signal

The pipeline has four stages: keyword screen, manager read, technical interview, and work sample. A certification is built for stage one. Recruiters and applicant tracking systems match it against the posting, and a "Security+ required" line is often a contract or insurance clause rather than a technical judgment.

Stage three is where the cert stops helping. A good interviewer probes the top of your resume, and a certification with no projects under it makes for a thin conversation. That is why an OSCP with no writeups reads as a red flag while a strong portfolio with no OSCP does not.

### Vendor-neutral versus vendor-specific

**Vendor-neutral** certifications (CompTIA, ISC2, ISACA, GIAC) test concepts that travel: how TCP works, what a control is, how risk gets assessed. They survive a change of employer.

**Vendor-specific** certifications (Cisco CCNA, Microsoft SC-200, AWS Security Specialty, OffSec OSCP) test one ecosystem in depth. They are more useful inside a shop that runs that stack, and they satisfy "must have X" filters that neutral certs do not.

A neutral cert says "I understand the field." A specific cert says "I can operate this environment." If you know your target employer's stack, one specific cert often beats a second neutral one.

### Associate, professional, expert

Most vendors tier their certifications, and the tier implies experience even when the exam does not enforce it.

- **Associate** assumes roughly 0-2 years and tests fundamentals: CompTIA's security line, Cisco's CCNA, ISC2's SSCP ((ISC)2 System Security Certified Practitioner).
- **Professional** assumes 3-5 years and tests judgment across scenarios rather than recall: Cisco's CCNP (Cisco Certified Network Professional), ISC2's CISSP. CISSP formally requires five years of paid experience across two or more domains, with a one-year waiver for a relevant degree or certification. Pass without the experience and you hold the "Associate of ISC2" designation until you finish it.
- **Expert** usually means a lab exam or peer review rather than more multiple choice; Cisco's CCIE (Cisco Certified Internetwork Expert) is a lab.

Sitting an expert exam early produces a certificate you cannot defend in conversation, and interviewers start at the top of the resume.

### Continuing education

Most certifications are subscriptions. You renew by earning **continuing education units** - CEUs at CompTIA, CPEs at ISC2, ISACA, and GIAC - through training, conferences, writing, or teaching.

| Body | Cycle | Requirement |
| --- | --- | --- |
| CompTIA (A+, Network+, Security+, Linux+) | 3 years | Around 50 CEUs, plus a renewal fee |
| ISC2 (CISSP, CCSP) | 3 years | 120 CPEs, plus an annual maintenance fee |
| ISACA (CISA, CISM) | 3 years | 120 CPEs, plus annual maintenance |
| GIAC (GSEC, GPEN, GWAPT, GCFA) | 4 years | 36 CPEs |
| Cisco (CCNA, CCNP) | 3 years | Retake the exam or pass a higher one |

Four certifications across three bodies is a standing commitment of several hundred credits per cycle. Check the vendor page for current numbers before you stack credentials.

### What each beginner exam covers

| Cert | Vendor | Focus | Take it when |
| --- | --- | --- | --- |
| CompTIA A+ | CompTIA | Hardware, OS, troubleshooting, basic networks | You are new to IT and want help-desk / lab fundamentals |
| CompTIA Network+ | CompTIA | Vendor-neutral networking | After [03](./03-networking-knowledge.md) |
| CompTIA Linux+ | CompTIA | Linux administration | After [02](./02-operating-systems-and-virtualization.md) |
| CompTIA Security+ | CompTIA | Broad security fundamentals, compliance, threats. SY0-701 is the exam in wide use; a successor (SY0-801) was scheduled to launch November 17, 2026, so check CompTIA's exam page for the version you are booking | After [05](./05-security-foundations.md) |
| CCNA | Cisco | Routing, switching, IOS, subnetting | You want network/admin roles or deeper networking |

| Cert | What the exam covers | Who it is for | Realistic study time | Expires |
| --- | --- | --- | --- | --- |
| A+ | Two exams: hardware, virtualization, OS install and troubleshooting, networking and security basics, operational procedure | People with no IT job yet, or help-desk staff formalizing what they do | 80-150 hours from zero; far less if you have built PCs | Yes, 3 years |
| Network+ | OSI model, media, IP addressing and subnetting, routing, wireless, network security, troubleshooting method | Anyone whose job touches networks; the standard pre-security networking cert | 60-100 hours with A+ level background | Yes, 3 years |
| Linux+ | Shell and filesystem, permissions, packages, services, storage, scripting, basic hardening | Admins who will live in a terminal | 60-120 hours; more if the CLI is new | Yes, 3 years |
| Security+ | Threats and vulnerabilities, architecture, implementation, operations, governance; multiple choice plus performance-based items | The generalist entry cert for security roles | 80-150 hours with Network+ level networking | Yes, 3 years |
| CCNA | Routing and switching, VLANs, spanning tree, OSPF, ACLs, NAT, wireless and automation basics, IOS CLI | Network engineering, or security roles that touch devices | 150-250 hours, and lab hours dominate | Yes, 3 years |

Prices and regional pricing move, and most vendors do not publish pass rates. Check the vendor page rather than budgeting from a blog post.

**Suggested order:** A+ (optional if you already support PCs) → Network+ → Security+ → CCNA if you enjoy routing/switching.

Security+ and CCNA are the most recognized first credentials for security roles. Neither is required to get a job.

### Choosing a path at a glance

```mermaid
flowchart TD
    G["Target role"] --> S{"SOC or incident response?"}
    S -- yes --> S1["Security+, then one practical blue-team cert"]
    G --> T{"Penetration testing?"}
    T -- yes --> T1["Security+ first; OSCP once you have writeups"]
    G --> A{"GRC or audit?"}
    A -- yes --> A1["Security+, then CISA or CISM once you have experience"]
```

### Choosing a path: three worked examples

**Career changer, no IT background.** The bottleneck is credibility, not knowledge. You need one broad credential a recruiter recognizes plus visible evidence you can operate.

1. Skip A+ unless you genuinely cannot troubleshoot a PC; it is a help-desk credential and will not shorten the path.
2. Network+ first - subnetting and the OSI model underpin chapters 03, 06, and 07.
3. Security+ next; it clears the first filter for analyst roles.
4. Run the 12-week plan in section 5 in parallel, then apply for SOC and analyst roles. A second advanced cert before your first job is usually a delaying tactic.

**IT support moving into security.** You have tickets, systems, and a manager who knows your work. Your gap is usually networking depth and vocabulary.

1. Skip A+.
2. Network+ or CCNA depending on your environment. If the company runs Cisco gear and will let you touch it, CCNA converts directly into internal work.
3. Security+ for the vocabulary and the filter.
4. Ask for one security-adjacent task at work - phishing triage, a vulnerability scan, an access review - then specialize via SC-200, GSEC, or the SOC path in [07](./07-defensive-security.md).

**Developer moving into AppSec.** You can already read code, which is the hard part for most applicants.

1. Skip A+ and Network+. Learn only the networking you need - HTTP, TLS, DNS, proxies - from chapter 03.
2. Security+ is optional: useful for enterprise HR filters, nearly useless for the work.
3. Go straight at application security: PortSwigger Web Security Academy, the OWASP Top 10 in [06](./06-offensive-security-part-1-attacks-and-web.md), secure code review in [09](./09-programming-for-security-part-3-secure-coding-habits.md).
4. Add GWAPT later as a credibility marker, and build evidence developers respect: a threat model for a real service, a fixed vulnerability with a regression test, a SAST rule that caught something.

---

<a id="advanced-certifications"></a>

## 2. Advanced certifications

| Cert | Focus | Best for |
| --- | --- | --- |
| CEH | Broad ethical hacking, tool awareness | Entry-level red team credibility (often considered weaker than OSCP) |
| OSCP | Hands-on offensive security, real exploit development and pivoting | Serious penetration testers |
| GPEN | Network penetration testing | Pentesters wanting GIAC credibility |
| GWAPT | Web application penetration testing | AppSec / web pentesting |
| GSEC | Broad security practitioner | Mid-level generalists |
| GIAC (family) | Specialized: forensics, incident response, cloud, etc. | Deep specialists |
| CISA | Audit, controls, governance | GRC / audit roles |
| CISM | Information security management | Security leadership |
| CISSP | Broad management-level security knowledge | Senior / manager roles (requires experience) |
| CREST | Accredited penetration testing (UK and internationally) | Consultants, especially UK/EU |

| Cert | What the exam covers | Realistic study time | Expires |
| --- | --- | --- | --- |
| CEH | Attack vocabulary, tool categories, legal and ethical framing; multiple choice with an optional practical variant | 60-120 hours | Yes, 3 years: 120 ECE credits plus an annual membership fee (about $80) |
| OSCP | Roughly 24 hours of hands-on work: enumerate and exploit several machines, escalate privileges, then write a professional report | 300-600 hours of lab time for most candidates | Current exam is OSCP+, valid 3 years; renew by recertifying or via the OffSec CPE program. Older OSCP certs do not expire |
| GPEN | Network penetration testing methodology, scoping, exploitation, reporting | 150-300 hours | Yes, 4 years |
| GWAPT | Web testing: injection, authentication, session management, APIs | 150-300 hours | Yes, 4 years |
| GSEC | Broad defensive and operational security across networks, endpoints, and incident handling | 150-250 hours | Yes, 4 years |
| CISA | IS audit process, IT governance, systems development, protection of information assets | 150-250 hours | Yes, 3 years, 120 CPEs |
| CISM | Security governance, risk management, program development, incident management - the management view | 120-200 hours | Yes, 3 years, 120 CPEs |
| CISSP | Eight domains from security and risk management through software development security; adaptive exam | 200-300 hours, plus the experience requirement | Yes, 3 years: 120 CPEs plus an annual maintenance fee (US$135) |
| CREST | Practical penetration testing assessments at several levels | Varies by level and by your existing lab hours | Check the vendor page |

### Practical blue-team certifications (SOC and detection)

These sit between the entry certs and OSCP. They test whether you can work an alert queue, not whether you can recall a definition. Prices and formats below are from vendor and third-party sources checked in late 2026; confirm on the vendor page before paying.

| Cert | Provider | Format | Cost model | Validity | Worth it when |
| --- | --- | --- | --- | --- | --- |
| BTL1 (Blue Team Level 1) | Security Blue Team, now Centri (renamed June 2026) | 24-hour open-book practical, 20 task-based challenges, 70% to pass | Training plus exam bundle (check current price) | Lifetime, no renewal fee | You want a cheap, practical first SOC cert and have no lab evidence yet |
| PSAA (Practical SOC Analyst Associate) | TCM Security | Practical Tier 1 and Tier 2 investigation, then a written report with findings, IOCs and recommendations | Per exam attempt; one free retake | Voucher valid 12 months; check the vendor page for credential expiry | You want a newer practical SOC cert and are comfortable with a smaller market footprint |
| CDSA (Certified Defensive Security Analyst) | Hack The Box | 7-day practical on HTB infrastructure, flags plus a professional report covering each intrusion phase | Voucher, plus the HTB Academy SOC Analyst path, which you must finish first | Check the HTB help center | You already have an Academy subscription and want the heaviest practical signal of the three |

**Verdict.** None of these replaces Security+ for recognition, and none is needed for a first job. The order that works for most people is: Security+, then one practical blue-team cert (BTL1 is the cheapest entry point; CDSA is the strongest signal but costs the most time), then build detection writeups in [07](./07-defensive-security.md). Do not stack two of them before you have applied for a job.

The pattern is worth noticing: the exams that cost the most time are the ones that make you produce something - OSCP's report, CISSP's breadth, CISA's audit reasoning. The cheapest ones test recognition. That correlation is a decent proxy for how much an interviewer will respect the credential.

**Rule:** do not collect advanced certs before you have a portfolio. An OSCP without any writeups is a red flag; a strong GitHub portfolio with no OSCP is not.

---

<a id="ctf-platforms"></a>

## 3. CTFs and lab platforms

Five practice platforms, in this order:

| Platform | Level | Best for |
| --- | --- | --- |
| [picoCTF](https://picoctf.org/) | Beginner | First taste of CTF: web, crypto, forensics, reverse |
| [TryHackMe](https://tryhackme.com/) | Beginner → intermediate | Guided paths, structured learning, SOC and pentest tracks |
| [VulnHub](https://www.vulnhub.com/) | Beginner → intermediate | Offline vulnerable VMs, unlimited retries |
| [HackTheBox](https://www.hackthebox.com/) | Intermediate → advanced | Realistic machines, active directory, pro labs |
| [pwn.college](https://pwn.college/) | Intermediate → advanced | Systems security, exploitation, low-level concepts |

**Additional strong resources** (not in the core list, but useful): PortSwigger Web Security Academy, OverTheWire (Bandit, Natas), Blue Team Labs, RangeForce, CloudGoat (for [cloud](./08-cloud-security.md)).

### What a CTF actually is

A **Capture the Flag** event is a competition built around hidden strings called **flags** - tokens in a fixed format, like `picoCTF{...}`, that you can only obtain by solving a challenge. You submit the token to a scoreboard and it credits the points. The format is a legitimate clue: if the expected answer is a 32-character hex string, the challenge probably wants a hash, not a password.

A CTF is not a simulation of a real incident. Real incidents are ambiguous, under-instrumented, and attached to a business. A CTF is a puzzle with a definite answer, which is exactly why it works for practice: you get a clean signal about whether you were right.

### The categories

| Category | What you actually do | Typical first challenge |
| --- | --- | --- |
| **Web** | Find and exploit flaws in a running app: SQL injection, XSS, SSRF, auth bypass, insecure deserialization | A login form with SQL injection in the username field |
| **Crypto** | Break weak cryptography: reused nonces, ECB mode leaks, small RSA exponents, classical ciphers | A message encrypted with a reused one-time pad |
| **Pwn** (binary exploitation) | Exploit memory corruption in a provided binary: stack overflow, format string, return-oriented programming, heap | A 64-bit binary with `gets()` and no stack canary |
| **Reversing** | Work out what a binary does: disassemble, decompile, find the check, derive the key | A license checker that compares input to a computed value |
| **Forensics** | Recover evidence from artifacts: disk images, memory dumps, pcaps, deleted files, steganography | A pcap where one stream carries an exfiltrated file |
| **OSINT** | Find information in public sources: metadata, social media, domain records, image geolocation | Identify a location from EXIF and background details |
| **Misc** | Everything else: jail escapes, esoteric languages, programming puzzles, hardware, radio | A Python sandbox that forgot to block one builtin |

Some events add hardware or radio categories that need physical gear. Stay in web, forensics, and crypto for your first month: pwn and reversing assume C and assembly and have the steepest initial curve.

### Jeopardy versus attack-defense

**Jeopardy** is the format most people mean: a board of independent challenges grouped by category and difficulty, solved at your own pace. You can stop, read documentation, and come back, and failure is private, which makes it the right format for learning.

**Attack-defense** gives every team a small network of running services. You keep your own services available to a checker - the **service level agreement**, or SLA, part of the score - while attacking the same services on other teams' networks to steal flags. It runs live for several hours and teaches a different skill set: operating under pressure, patching a live service without breaking it, and coordinating with teammates.

A third format, **king of the hill**, gives everyone the same target and scores whoever holds it longest.

### How scoring works

- **Static points.** Fixed value per challenge; rewards solving hard ones.
- **Dynamic points.** Starts high, drops as more teams solve; early solves are worth more.
- **Bonus and penalty.** First-blood bonuses, time penalties for outages, deductions for touching out-of-scope targets.

Two consequences. In a dynamic event, three hours on one 500-point challenge while four 100-point challenges sit untouched is a bad trade. And the scoreboard tells you where the crowd is: if many teams solved a challenge you cannot, your approach is wrong, not the challenge.

### How to use a CTF properly

1. Pick one challenge. Set a 45-minute timer.
2. Take notes as you go: what you tried, what failed, why.
3. At 45 minutes, read one hint - not the full writeup.
4. After solving, write your own writeup anyway.
5. Re-solve it a week later from memory.

The writeup is the deliverable. Solving without explaining is half the value.

### Learning from a challenge without spoiling it

The failure mode is familiar: you get stuck, open the writeup, read the answer, feel relieved, and learn nothing. Control *how much* you read.

Use a **hint ladder** and stop at the first rung that unsticks you:

1. Re-read the title and description. Titles are hints more often than you think.
2. Enumerate again: rescan, re-read the source, list every parameter. Most stalls are missed enumeration, not missing technique.
3. Name the category of bug; that usually points at the tool.
4. Read one line of a writeup - the sentence naming the technique, not the payload.
5. Read the technique section only, close the tab, and try again.
6. Read the full solution, close it, and rebuild the exploit from scratch without looking.

Two rules. Write your own writeup **before** reading anyone else's, even a bad one, because writing forces you to notice what you do not understand. And wait 24 hours before a full solution; many challenges that feel impossible at midnight are obvious the next morning. If you do read one, mark it "solved with solution" and re-attempt it cold in two weeks - the re-attempt is the practice.

---

<a id="writeup-template"></a>

## 4. Writeup template

```markdown
# <Platform> - <Challenge name>

Category: Web / Crypto / Pwn / Forensics / Reverse
Difficulty: Easy / Medium / Hard
Date: 2026-11-28

### 1. Recon
What information did I gather? Ports, files, pages, headers, strings.

### 2. Vulnerability
What was wrong, and why did it work? Tie it to a concept:
[SQLi](./06-offensive-security-part-1-attacks-and-web.md),
[broken auth](./05-security-foundations-part-1-principles-and-identity.md), etc.

### 3. Exploitation
Step-by-step commands, with output. Redact flags if required by the platform.

### 4. Root cause & fix
How would a developer prevent this? How would a defender detect it?

### 5. Lessons
What I learned, what I would try first next time.
```

Publish these to a GitHub repo or blog. That becomes evidence for [11 - Capstone Projects](./11-capstone-projects.md) and answers to interview questions in [10](./10-specializations-and-career.md).

Each section has a job, and weak writeups fail one specifically. **Recon** must show commands and real output - "`nmap -sV` showed 22, 80, 8080; 8080 served a Tomcat manager that accepted default credentials" beats "I ran nmap." **Vulnerability** must explain the mechanism, not the name: what did the application fail to do? **Exploitation** must be reproducible, including the dead ends, because they are the interesting part. **Root cause & fix** is what separates a hobbyist writeup from a professional one - code-level cause, fix, and one detection idea. **Lessons** must change your behavior: "I checked the login form last; next time I test authentication first, because it was the intended path" is useful, "I learned about SQLi" is not.

Do not publish flags from an active competition, do not publish other people's solutions as your own, and respect platform rules about writeups during a live event.

---

<a id="practice-plan"></a>

## 5. A 12-week deliberate practice plan

| Weeks | Focus | Activities |
| --- | --- | --- |
| 1-2 | Networking + Linux reps | 30 subnetting problems/day; OverTheWire Bandit levels 0-15 |
| 3-4 | Web basics | PortSwigger Academy: SQLi, XSS, CSRF, auth labs |
| 5-6 | Guided boxes | TryHackMe: Intro to Pentesting, Linux Fundamentals, 10 easy machines |
| 7-8 | CTF sampling | picoCTF archive: 5 challenges per category, writeups for each |
| 9-10 | Mid-level machines | HackTheBox starting point + 5 easy boxes, 2 writeups/week |
| 11-12 | Specialize | Blue team: 5 SOC challenges; Red team: 5 HTB medium boxes; Cloud: 3 CloudGoat scenarios |

Track hours and writeups, not just boxes rooted. A realistic target is **5-8 hours/week**.

### The principles behind the plan

**Spaced repetition.** Memory decays, and each successful recall at a longer interval flattens the curve. A port you look up once is gone in a week; the same port reviewed after one day, three days, a week, and three weeks is still there in a month. That is why the plan revisits subnetting in weeks 1, 5, and 9, and why you re-solve challenges later.

Use it deliberately for facts that must be instant: common ports, HTTP status codes, Windows event IDs, ATT&CK tactic names, the OWASP Top 10, subnet boundaries. Keep the deck small - 150 cards you review for a year beat 2,000 you abandon. One question per card, and put the *why* on the back.

**Interleaving.** Twenty SQL injection labs in a row feels productive because you get good at SQL injection fast. It also teaches you to expect SQL injection, which is not the skill you need. Interleaved practice mixes categories so you must first decide *which* approach applies. That decision is the job. It feels worse and tests better, which is why weeks 7-8 sample five challenges per category rather than twenty from one.

**Deliberate practice versus repetition.** Repetition is doing the thing again. Deliberate practice is attacking a *specific weakness* at the edge of your ability, with immediate feedback, at full attention, then adjusting. Rooting ten easy boxes on autopilot is repetition. Failing at one medium box because you cannot pivot, reading exactly enough to learn the pivot, then doing a second box that requires the same pivot is deliberate practice.

So every session needs a **named target weakness** written down before you start. "Get better at web" is not a target. "Complete one SSRF lab without reading the hint" is.

**Feedback.** Skill without feedback plateaus and consolidates bad habits. Your feedback is the flag (did it work), the writeup (can I explain it), and a second attempt (can I reproduce it). With none of those, you are practicing recall of a walkthrough.

### Keeping a lab notebook

Use the note template in [00](./00-how-to-use-this-guide.md), with two sections added for CTF and box work: **Dead ends** (what you tried, how long, why you dropped it) and **Next time** (the step you skipped). Keep notes as one Markdown file per session in your portfolio repo: plain text, grep-able, no proprietary format.

The dead ends section is the most valuable and the most often skipped. It is also raw material for interviews, because "tell me about a time you got stuck" is standard and a real dead-end story beats a rehearsed one.

### Measuring progress

Count inputs and outputs, not badges. Four metrics, tracked weekly:

| Metric | What to record | What it tells you |
| --- | --- | --- |
| Focused hours | Hours with a timer running and no second screen | Whether you are practicing or browsing |
| Writeups published | Count, with links | Whether you can explain what you did |
| Concepts at level 2 or 3 | From the [skill matrix](./10-specializations-and-career.md) | Whether knowledge is compounding |
| Unaided solve rate | Challenges solved without hints, as a fraction | Whether you are learning or following |

The last one is the honest one. If your unaided solve rate falls while your hours rise, you are reading too many writeups. If it rises slowly while hours hold steady, the plan works, regardless of how many boxes sit on your profile.

A monthly review takes twenty minutes: re-rate the skill matrix, count writeups, list three techniques you can now do without notes, and pick the two weakest rows as next month's targets.

### What to do when you stall

Three usual causes. If you cannot start, the task is too big - shrink it to one lab. If you start and quit, it is too hard - drop a difficulty level and finish something. If you finish but cannot explain it, you skipped the writeup - write it before starting anything new.

The one response that never works is switching platforms. A new platform resets your progress and teaches you the interface, not the skill.

---

## Common mistakes

- Buying a certification course before touching a lab.
- Grinding boxes without writing anything down.
- Reading writeups too early - you learn the answer, not the method.
- Only doing offensive challenges and never analyzing logs.
- Chasing "hard" labels before finishing the fundamentals.
- Collecting certifications to avoid the discomfort of applying for jobs.
- Treating a passed exam as proof of skill, then freezing when a real system does not behave like the practice questions.
- Letting a certification lapse because nobody budgeted the continuing education time.

---

## Checklist

**Beginner Certifications**

- [ ] CompTIA A+
- [ ] CompTIA Network+
- [ ] CompTIA Linux+
- [ ] CompTIA Security+
- [ ] CCNA

**Advanced Certifications**

- [ ] CEH
- [ ] CISA
- [ ] CISM
- [ ] GSEC
- [ ] GPEN
- [ ] GWAPT
- [ ] GIAC
- [ ] OSCP
- [ ] CREST (Council of Registered Ethical Security Testers)
- [ ] CISSP

**Practical Blue-Team Certifications**

- [ ] BTL1
- [ ] PSAA
- [ ] CDSA

**CTFs (Capture the Flag)**

- [ ] HackTheBox
- [ ] TryHackMe
- [ ] VulnHub
- [ ] picoCTF
- [ ] pwn.college

## References

Authoritative sources for the main claims in this chapter. Check the current version before citing a number.

- [CompTIA certifications](https://www.comptia.org/certifications)
- [ISC2 CISSP](https://www.isc2.org/certifications/cissp)
- [OffSec certifications](https://www.offsec.com/)
- [Hack The Box](https://www.hackthebox.com)

---

---

**Previous:** [03 Networking Knowledge](./03-networking-knowledge.md) · **Next:** [05 - Security Foundations](./05-security-foundations.md)
