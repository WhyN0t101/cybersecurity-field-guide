# 00 - How to use this guide

[Guide home](../README.md) · **You are here** · [Next: 01 Fundamental IT Skills](./01-fundamental-it-skills.md)

This chapter sets up the way you will study. Spend 30 minutes here once, then come back only when your routine stops working.

---

## Who this is for

The core of this guide is reading and understanding. For each topic, the goal is that you can explain it in your own words, including how it works and why it matters.

Labs are **optional practice**. They are there when you want to see a concept in action, build muscle memory, or produce portfolio evidence. You do not need to complete them to finish a chapter or mark a topic as understood. Reading the explanation, working through the examples, and being able to teach the idea back is enough.

That said, security is a practical craft. If you have the time and a safe environment, the labs turn recognition into fluency. Treat them as a bonus, not a toll gate.

---

## Reading order

Read in this order the first time. Each chapter assumes the ones before it.

1. [01 Fundamental IT skills](./01-fundamental-it-skills.md): hardware, OS basics, the network in one page.
2. [02 Operating systems and virtualization](./02-operating-systems-and-virtualization.md): permissions, processes, VMs.
3. [03 Networking knowledge](./03-networking-knowledge.md): models, addressing, DNS, TLS. Read the five parts in order.
4. [05 Security foundations](./05-security-foundations.md): CIA, identity, governance, cryptography. Read part 1 and part 2 before part 3.
5. [04 Certifications and deliberate practice](./04-certifications-and-deliberate-practice.md): choose certs once you know the material.
6. [07 Defensive security](./07-defensive-security.md): detection, logs, incident response, hunting.
7. [06 Offensive security](./06-offensive-security.md): read after 07, so you know what the defenders see.
8. [08 Cloud security](./08-cloud-security.md) and [09 Programming for security](./09-programming-for-security.md): in either order.
9. [10 Specializations and career](./10-specializations-and-career.md) and [11 Capstone projects](./11-capstone-projects.md) last.

Appendices are reference material: use them while you read, not as chapters.

## Minimum setup

You do **not** need an expensive machine. You need:

| Need           | Minimum                      | Better                                   |
| -------------- | ---------------------------- | ---------------------------------------- |
| Host OS        | Windows, macOS, or Linux     | Linux host with 32 GB RAM                |
| RAM            | 8 GB                         | 16-32 GB                                 |
| Disk           | 80 GB free SSD               | 200 GB free NVMe                         |
| Virtualization | VirtualBox (free)            | VMware Workstation / Proxmox             |
| Browser        | Chrome or Firefox            | Plus a separate browser profile for labs |
| Notes          | Markdown files in a Git repo | Obsidian / Logseq with backlinks         |

If you plan to do the labs, follow [Appendix A - Lab Setup](./appendix-a-lab-setup.md) before chapter 02. The guide is readable without it: every lab is self-contained and optional. Build the lab when you want hands-on practice, not as a prerequisite for understanding the chapters.

---

## The study loop

```mermaid
flowchart LR
    A[Read one section] --> B[Explain it back]
    B --> C{Want practice?}
    C -- Yes --> D[Do the optional lab]
    C -- No --> E[Write a 5-minute note]
    D --> E
    E --> A
```

**Read one section.** Not a whole chapter. One section, ~10-15 minutes. Read the explanation and the worked example, not just the tables.

**Explain it back.** Close the page and say the idea out loud, or write it in two sentences. If you cannot explain subnetting to a non-technical friend in 60 seconds, you do not know it yet. This step is the actual test of understanding.

**Do the optional lab, if you want.** The labs are deliberately small: 15-60 minutes. They are the fastest way to make an abstract concept concrete, but they are not required. Skip them on a busy week and come back later.

**Write a five-minute note.** Use the template below. This is where the knowledge sticks, and it becomes portfolio material later ([11 - Capstone Projects](./11-capstone-projects.md)). A note about what you understood is just as valid as a lab writeup.

**Break something on purpose (optional).** If you do run the lab, change a setting, disable a service, block a port. Understanding failure teaches more than following instructions.

---

## A 12-week first pass

This is a *first pass*, not mastery. The goal is to see the whole map before specializing. The reading is the plan; the practice column is optional.

| Week | Read                                                                                                | Optional practice                                |
| ---- | --------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| 1    | [00](./00-how-to-use-this-guide.md), [01](./01-fundamental-it-skills.md)                            | Hardware/port inventory of your machine          |
| 2    | [02](./02-operating-systems-and-virtualization.md)                                                  | Home lab built; 3 VMs with snapshots             |
| 3    | [03](./03-networking-knowledge.md) first half                                                       | Wireshark capture: DNS + TCP handshake annotated |
| 4    | [03](./03-networking-knowledge.md) second half                                                      | Subnetting worksheet, 20 problems solved         |
| 5    | [04](./04-certifications-and-deliberate-practice.md), [05](./05-security-foundations.md) first half | Threat model of one personal app                 |
| 6    | [05](./05-security-foundations.md) second half                                                      | Risk register + TLS inspection note              |
| 7    | [06](./06-offensive-security.md) first half                                                         | DVWA/Juice Shop: SQLi + XSS writeup              |
| 8    | [06](./06-offensive-security.md) second half                                                        | Nmap + Metasploit lab report                     |
| 9    | [07](./07-defensive-security.md) first half                                                         | Log analysis exercise in Splunk                  |
| 10   | [07](./07-defensive-security.md) second half                                                        | IR tabletop + incident report                    |
| 11   | [08](./08-cloud-security.md), [09](./09-programming-for-security.md)                                | CloudGoat scenario + Python log parser           |
| 12   | [10](./10-specializations-and-career.md), [11](./11-capstone-projects.md)                           | Pick a capstone and write its plan               |

After week 12, choose a lane in [10 - Specializations & Career](./10-specializations-and-career.md) and go deep.

---

## Note template

Save one file per lab, e.g. `notes/2026-11-28-dns-capture.md`:

```markdown
# Lab: DNS capture with Wireshark

Date: 2026-11-28
Chapter: 03 - Networking Knowledge
Environment: Kali 2026.x VM, NAT adapter

## Goal
See a real DNS query and response and identify the answer IP.

## Commands / steps
1. `sudo wireshark` → capture on eth0
2. Filter: `dns`
3. `dig example.com`

## What I observed
- Query ID 0x4a21, question A example.com
- Answer: 104.18.x.x
- Response came from 192.168.1.1 in 18 ms

## What broke
Initially saw no packets because the VM was on NAT and I filtered on the wrong interface.

## What I would do differently
Set the capture filter before starting, and use `ip a` to confirm the interface first.

## Topics touched
- Understand the OSI Model
- Common Protocols and their Uses
- Packet Sniffers
```

These notes become CTF writeups, pentest report appendices, and interview stories with almost no extra work.

---

## How a chapter is laid out

Every core chapter has the same shape:

1. **Why it matters** - what breaks if you skip it.
2. **Concepts** - the explanation, with diagrams where useful.
3. **Optional labs** - concrete steps, if you want hands-on practice.
4. **Common mistakes** - the traps that waste time.
5. **Checklist** - the exact topic names from the topic index.
6. **Next** - where to go.

Anchors are explicit (e.g. `#rules-of-engagement`) so the [topic index](./topic-index.md) links stay stable.

Very long chapters ([03](./03-networking-knowledge.md), [06](./06-offensive-security.md), [07](./07-defensive-security.md), [08](./08-cloud-security.md), [09](./09-programming-for-security.md)) are split into numbered parts, and [05](./05-security-foundations.md) is split into four parts. The chapter page keeps the introduction, the labs, the common mistakes and the checklist, and links to each part in order.

Every part opens with **learning outcomes** - what you should be able to do when you finish it. When you finish a chapter, answer its questions in [Appendix G - Self-test](./appendix-g-self-test.md) before moving on. Answer first, then open the answer.

---

## Failure modes to avoid

| Failure mode               | Fix                                                                                                  |
| -------------------------- | ---------------------------------------------------------------------------------------------------- |
| Tool collecting            | Learn one tool per concept; add tools only when a lab demands one                                    |
| Tutorial hopping           | Finish a chapter's labs before opening another resource                                              |
| No notes                   | Write the 5-minute note even when the lab "went fine"                                                |
| Copy-pasting commands      | Type commands manually twice; read `--help` once                                                     |
| Testing without permission | Use only your lab or written-scope targets; see [06](./06-offensive-security-part-1-attacks-and-web.md) |
| Cert-first ordering        | Take [04](./04-certifications-and-deliberate-practice.md) *alongside* 01-03, not instead of labs     |

---

## Progress check

Before you leave this chapter, you should be able to:

- [ ] State the four steps of the study loop.
- [ ] Name the lab VMs and their network modes in [Appendix A](./appendix-a-lab-setup.md) (only needed if you plan to do labs).
- [ ] Create your notes repository and one note using the template above.
- [ ] Write down a realistic weekly time budget and protect it.

## Legal boundaries and responsible disclosure

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

Practise only on systems you own or have written permission to test. A lab VM you built, a deliberately vulnerable app such as DVWA (Damn Vulnerable Web Application) or Juice Shop, and a cloud account you pay for and control are all fine. A company's website, a neighbour's Wi-Fi, a stranger's cloud account, and a public service you did not sign up for are not, even if the attack looks harmless. Unauthorised access is a crime in most countries, and "I was only testing" is not a defence.

Before testing anything that is not your own lab, get written scope from the owner: targets, dates, allowed techniques, and a contact if something breaks. Keep that document with your notes.

If you find a real vulnerability in someone else's system, stop testing, do not access more data than you need to prove the issue, and report it through their security contact, a published `security.txt`, or a coordinated-disclosure programme. Give them a reasonable time to fix it before you publish anything. Keep your write-up free of their real data, credentials, and customer details.

Your portfolio should show the method and the fix. It should not contain a working exploit against a live system, a real target's address, or someone else's data.

## References

Sources for the study method in this chapter.

- [The Learning Scientists: six evidence-based learning strategies](https://www.learningscientists.org/)
- [Retrieval Practice: a guide to test-enhanced learning](https://www.retrievalpractice.org/)
- [OpenStax Psychology 2e, ways to enhance memory](https://openstax.org/books/psychology-2e/pages/8-4-ways-to-enhance-memory)

---
