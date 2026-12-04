---
name: write-emails
description: Write a 3-step cold email sequence per person from outputs/people.csv, using only facts with links and proof listed in CLAUDE.md.
---

# write emails

Read CLAUDE.md ("How we write", "Proof we can use"), data/voice.txt if it exists, and outputs/people.csv.

For each person write 3 emails into `outputs/emails.md`, in exactly this format (the sequence check hook reads it):

    ## <name> @ <company> | step 1
    <email>
    facts used:
    - <fact> (<link>)

Rules:
- step 1 opens on their situation, from why_now. Something true they can check.
- one useful free thing per email (3 ideas, a short audit, a sample list). Each step offers a different one. Only offer things that can really be delivered this week.
- under 90 words, plain text, no links, no "quick question".
- proof only from CLAUDE.md. If there's none, don't use any.
- every fact in the email is listed under "facts used" with its link.

Write 2 people first and show them. Ask "this the vibe?" Then do the rest.
When the hooks flag something (banned words, word count, missing facts list), fix it before moving on.
