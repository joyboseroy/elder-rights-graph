# Elder Rights Graph

A small legal-recourse tool for India's Maintenance and Welfare of Parents
and Senior Citizens Act, 2007. Describe a situation in plain language, get
back the exact, verbatim section of the Act that applies, the remedy
available, and which authority to approach.

## Why this exists

Most "AI for law" demos work over case law corpora, large, messy, and
genuinely hard to extract clean structured data from at scale (see the
[falkor-irac](https://github.com/joyboseroy/falkor-irac) project's known
limitations around automated judgment extraction). This project takes a
different, narrower approach: one finite, well-defined statute, hand
verified against the official government text, with no LLM extraction
step on the legal content itself.

The Maintenance and Welfare of Parents and Senior Citizens Act, 2007 is a
real, practical piece of legislation that gives Indian senior citizens a
fast, inexpensive route to claim maintenance from their children, void a
property transfer made on a broken promise of care, and report abandonment
as a criminal offence, but the Act itself is dense legal language that
most people who need it will never read. This tool is a bridge: type your
situation the way you'd actually describe it to a friend, get back the
real legal text and a plain-language remedy.

## How it works, and what's different from a typical LLM legal tool

1. All section text in `seed_elder_rights_graph.py` is copied directly
   from the official Act text published by the Government of India at
   [indiacode.nic.in](https://www.indiacode.nic.in/bitstream/123456789/8865/1/200756senior_citizenact.pdf),
   verified by direct fetch, not summarized from a secondary source.
2. 16 common real-world situations are hand-mapped to the sections that
   actually address them (e.g. "my son took my house and won't take care
   of me" maps to Section 23, property transfer voidance).
3. When you describe your own situation, an LLM (Groq, Llama 3.3 70B)
   does exactly one job: pick which of the 16 pre-written situations is
   the closest match. **It never generates, paraphrases, or summarizes
   the legal text itself**, that text is always printed verbatim from
   the hand-verified source. This sidesteps the citation-fidelity problem
   found in LLM-extracted legal/philosophical tools (see
   [vada-simulator's FINDINGS.md](https://github.com/joyboseroy/vada-simulator/blob/main/FINDINGS.md)
   for a real example of how that can go wrong): there's no paraphrase
   step for the legal content to drift during.

This is a small, deliberately constrained design: a graph of 19 sections
and 16 situations, not an attempt to cover the full Act or every possible
scenario. See Limitations below.

## Setup

```bash
pip install falkordblite "redis<8.0" groq --break-system-packages
export GROQ_API_KEY=gsk_your_key_here

python3 seed_elder_rights_graph.py
```

This seeds a small embedded FalkorDBLite database (file-based, no Docker,
no server to manage) with the section and situation data.

## Usage

```bash
python3 ask_elder_rights.py "my son took my house and won't take care of me anymore"
python3 ask_elder_rights.py "my daughter is not giving me money for medicine"
python3 ask_elder_rights.py "I disagree with what the tribunal decided"
```

Sample output:

```
Closest match: I gave my house to my child as a gift on the understanding
that they would take care of me, but they are now refusing to provide for
me or want to evict me.

RELEVANT SECTIONS:

  Section 23 — Transfer of property to be void in certain circumstances
  "Where a senior citizen has transferred property by gift or otherwise,
  on condition that the transferee provide basic amenities and physical
  needs, and the transferee refuses or fails to provide them, the
  transfer shall be deemed to have been made by fraud, coercion, or undue
  influence, and may be declared void by the Tribunal at the option of
  the transferor."

REMEDY: Apply to have the property transfer declared void on grounds of
fraud, coercion, or undue influence. The Tribunal can declare the
transfer void and the property can be reclaimed.

AUTHORITY TO APPROACH: Maintenance Tribunal
```

## Schema

```
(:Situation {id, description})
    -[:ADDRESSED_BY]-> (:Section {number, title, text})
    -[:RESULTS_IN]->   (:Remedy {description})
    -[:INVOLVES]->     (:Authority {name})
```

19 sections of the Act are stored, covering the sections most relevant to
the 16 curated situations (definitions, maintenance applications, the
Tribunal process, appeals, property transfer voidance, abandonment as a
criminal offence, old age homes, and medical support).

## Files

| File | Purpose |
|---|---|
| `seed_elder_rights_graph.py` | Hand-curated section text + situation data, loads into FalkorDBLite |
| `ask_elder_rights.py` | CLI: matches a plain-language situation to the right section/remedy/authority |

## Limitations, stated plainly

- **This covers 16 common scenarios, not the full Act.** The Act has 32
  sections; not all are represented here, and many real situations won't
  cleanly match one of the 16 curated entries. If nothing matches, the
  tool says so explicitly rather than forcing a bad match.
- **This is not legal advice.** It's an informational starting point. The
  monetary limits (e.g. the Rs 10,000/month maximum maintenance allowance
  in Section 9) and procedures shown here reflect the Act as fetched from
  the official source; state-specific rules made under Section 32 of the
  Act, or subsequent amendments, may have changed specifics not reflected
  here.
- **The matching step uses an LLM** to pick the closest pre-written
  situation, this means an unusual or oddly-phrased query could match the
  wrong entry. The legal text itself is always exact, but which entry it
  picked could be a mismatch worth double-checking against the listed
  scenario description before relying on it.
- For anything not covered or where you're unsure, contact the
  Maintenance Officer (District Social Welfare Officer) in your district,
  who is legally designated to assist parents under Section 18 of the Act
  at no cost.

## Citation / source

Section text sourced from the official Act:
> The Maintenance and Welfare of Parents and Senior Citizens Act, 2007
> (Act No. 56 of 2007). Government of India.
> https://www.indiacode.nic.in/bitstream/123456789/8865/1/200756senior_citizenact.pdf

## License

Code: MIT. The Act text itself is a Government of India public document
and is reproduced here as excerpts for informational purposes.
