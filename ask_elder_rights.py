"""
ask_elder_rights.py

Given a plain-language description of a situation, finds the closest
matching grievance in the elder rights graph (seeded from the real
Maintenance and Welfare of Parents and Senior Citizens Act, 2007) and
reports the applicable section(s), the exact section text, the remedy,
and which authority to approach.

Matching is done by retrieving ALL situations and letting an LLM pick the
best match (rather than fuzzy string matching), then the tool prints the
EXACT stored section text and remedy, the LLM does not generate or
paraphrase the legal content itself, it only selects which pre-verified
entry is most relevant. This avoids the citation-fidelity problem found
in the philosophy debate tool: there is no paraphrase step for the legal
text itself.

Usage:
    python3 ask_elder_rights.py "my son took my house and won't take care of me"
"""

import argparse
import os
import sys
from groq import Groq
from seed_elder_rights_graph import connect_elder_rights, SECTIONS

MODEL_NAME = "llama-3.3-70b-versatile"

DISCLAIMER = (
    "\nThis is informational only, based on the Maintenance and Welfare of Parents and "
    "Senior Citizens Act, 2007, and is not a substitute for legal advice. Procedures and "
    "monetary limits may have been amended by state-specific rules since this tool was built. "
    "Consult the Maintenance Officer in your district or a legal aid clinic for your specific case."
)


def get_all_situations(graph):
    query = """
    MATCH (sit:Situation)-[:RESULTS_IN]->(r:Remedy)
    MATCH (sit)-[:INVOLVES]->(a:Authority)
    MATCH (sit)-[:ADDRESSED_BY]->(s:Section)
    RETURN sit.id AS id, sit.description AS description, r.description AS remedy,
           a.name AS authority, collect(s.number) AS sections
    """
    result = graph.query(query, {})
    situations = []
    for row in result.result_set:
        situations.append({
            "id": row[0], "description": row[1], "remedy": row[2],
            "authority": row[3], "sections": row[4],
        })
    return situations


def find_best_match(client, user_query, situations):
    listing = "\n".join(
        f"[{s['id']}] {s['description']}" for s in situations
    )
    system_prompt = """You match a person's described situation to the single closest
pre-written grievance entry from a fixed list. Respond with ONLY the bracketed id, e.g.
[situation_3], nothing else. If nothing is a reasonable match, respond with [NONE]."""
    user_msg = f"Person's situation: {user_query}\n\nAvailable entries:\n{listing}\n\nBest match:"
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_msg}],
        temperature=0,
    )
    answer = resp.choices[0].message.content.strip()
    matched_id = answer.strip("[]")
    if matched_id == "NONE":
        return None
    for s in situations:
        if s["id"] == matched_id:
            return s
    return None


def print_result(matched, graph):
    print(f"\nClosest match: {matched['description']}\n")
    print(f"RELEVANT SECTIONS:")
    for sec_num in matched["sections"]:
        info = SECTIONS.get(sec_num, {})
        print(f"\n  Section {sec_num.replace('_', '(')}{')' if '_' in sec_num else ''} "
              f"\u2014 {info.get('title', 'Unknown')}")
        print(f"  \"{info.get('text', '(text not found)')}\"")
    print(f"\nREMEDY: {matched['remedy']}")
    print(f"\nAUTHORITY TO APPROACH: {matched['authority']}")
    print(DISCLAIMER)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("situation", help="Describe your situation in plain language")
    args = parser.parse_args()

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("GROQ_API_KEY not set.")
        sys.exit(1)

    client = Groq(api_key=api_key)
    graph = connect_elder_rights()
    situations = get_all_situations(graph)

    if not situations:
        print("No situations found in the graph. Run seed_elder_rights_graph.py first.")
        sys.exit(1)

    matched = find_best_match(client, args.situation, situations)
    if matched:
        print_result(matched, graph)
    else:
        print("\nNo close match found in the current set of situations. "
              "This tool covers a curated subset of common scenarios under the "
              "Maintenance and Welfare of Parents and Senior Citizens Act, 2007, "
              "not the full Act. For anything not covered, consult the Maintenance "
              "Officer in your district.")
        print(DISCLAIMER)


if __name__ == "__main__":
    main()
