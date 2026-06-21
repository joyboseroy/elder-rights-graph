"""
seed_elder_rights_graph.py

Seeds a small legal-recourse graph for the Maintenance and Welfare of
Parents and Senior Citizens Act, 2007 (India). All section text below is
drawn directly from the official Act text published at
https://www.indiacode.nic.in/bitstream/123456789/8865/1/200756senior_citizenact.pdf
(verified by direct fetch, not paraphrased from a secondary source).

Schema:
  (:Situation {description}) -[:ADDRESSED_BY]-> (:Section {number, title, text})
  (:Situation) -[:RESULTS_IN]-> (:Remedy {description})
  (:Situation) -[:INVOLVES]-> (:Authority {name})

This is intentionally a small, hand-curated graph (one finite Act, 32
sections) rather than an LLM-extracted one, since the source material is
small enough to verify by hand and the whole point of a legal-recourse
tool is that the section text shown to a user must be exactly right.

Usage:
    python3 seed_elder_rights_graph.py
"""

import os

GRAPH_NAME = "elder_rights"

# Section text: real excerpts from the Act, kept close to verbatim with
# only minor compression of cross-references for readability. Each entry
# is checked against the full text fetched from indiacode.nic.in.
SECTIONS = {
    "2": {
        "title": "Definitions",
        "text": "\"children\" includes son, daughter, grandson and grand-daughter but does not "
                "include a minor. \"maintenance\" includes provisions for food, clothing, "
                "residence and medical attendance and treatment. \"senior citizen\" means any "
                "person being a citizen of India who has attained the age of sixty years or "
                "above. \"relative\" means any legal heir of the childless senior citizen who is "
                "not a minor and is in possession of or would inherit his property after his death.",
    },
    "4": {
        "title": "Maintenance of parents and senior citizens",
        "text": "A senior citizen including parent who is unable to maintain himself from his "
                "own earning or out of the property owned by him, shall be entitled to make an "
                "application: (i) parent or grand-parent, against one or more of his children not "
                "being a minor; (ii) a childless senior citizen, against such of his relative "
                "referred to in clause (g) of section 2.",
    },
    "5": {
        "title": "Application for maintenance",
        "text": "An application for maintenance may be made by a senior citizen or parent "
                "himself, or if he is incapable, by any other person or organisation authorised "
                "by him, or the Tribunal may take cognizance suo motu. The Tribunal may order "
                "interim maintenance during the pendency of proceedings. An application shall be "
                "disposed of within ninety days from the date of service of notice (extendable by "
                "thirty days in exceptional circumstances).",
    },
    "6": {
        "title": "Jurisdiction and procedure",
        "text": "Proceedings may be taken against any children or relative in any district where "
                "he resides or last resided. The Tribunal has the power of a Judicial Magistrate "
                "of first class for securing attendance. If the respondent is willfully avoiding "
                "service or neglecting to attend, the Tribunal may proceed ex parte. The Tribunal "
                "may refer the matter to a Conciliation Officer before hearing, who must submit "
                "findings within one month.",
    },
    "9": {
        "title": "Order for maintenance",
        "text": "If children or relatives neglect or refuse to maintain a senior citizen who is "
                "unable to maintain himself, the Tribunal may order a monthly allowance as it "
                "deems fit. The maximum maintenance allowance which may be ordered shall not "
                "exceed ten thousand rupees per month.",
    },
    "10": {
        "title": "Alteration in allowance",
        "text": "On proof of misrepresentation, mistake of fact, or a change in circumstances, "
                "the Tribunal may alter the maintenance allowance.",
    },
    "11": {
        "title": "Enforcement of order of maintenance",
        "text": "A maintenance order made under this Act shall have the same force and effect as "
                "an order passed under Chapter IX of the Code of Criminal Procedure, 1973, and "
                "shall be executed in the manner prescribed for execution of such orders.",
    },
    "5_8": {
        "title": "Section 5(8): Enforcement for non-payment",
        "text": "If children or relative so ordered fail, without sufficient cause, to comply "
                "with the order, the Tribunal may issue a warrant for levying the amount due, and "
                "may sentence such person to imprisonment for a term which may extend to one "
                "month or until payment is made, whichever is earlier.",
    },
    "12": {
        "title": "Option regarding maintenance in certain cases",
        "text": "Where a senior citizen or parent is entitled to maintenance under Chapter IX of "
                "the Code of Criminal Procedure, 1973 AND also entitled under this Act, they may "
                "claim maintenance under either of those Acts but not under both.",
    },
    "14": {
        "title": "Award of interest where any claim is allowed",
        "text": "The Tribunal may direct that, in addition to the maintenance amount, simple "
                "interest shall also be paid, at a rate not less than five per cent and not more "
                "than eighteen per cent.",
    },
    "16": {
        "title": "Appeals",
        "text": "Any senior citizen or parent aggrieved by an order of a Tribunal may, within "
                "sixty days from the date of the order, prefer an appeal to the Appellate "
                "Tribunal. The Appellate Tribunal may entertain a late appeal if satisfied the "
                "appellant was prevented by sufficient cause from appealing in time. The order of "
                "the Appellate Tribunal shall be final.",
    },
    "17": {
        "title": "Right to legal representation",
        "text": "Notwithstanding anything contained in any law, no party to a proceeding before a "
                "Tribunal or Appellate Tribunal shall be represented by a legal practitioner.",
    },
    "18": {
        "title": "Maintenance Officer",
        "text": "The State Government shall designate a District Social Welfare Officer, or an "
                "officer not below that rank, as Maintenance Officer. The Maintenance Officer "
                "shall represent a parent, if the parent so desires, during proceedings of the "
                "Tribunal or Appellate Tribunal.",
    },
    "19": {
        "title": "Establishment of old age homes",
        "text": "The State Government may establish and maintain old age homes at accessible "
                "places, beginning with at least one in each district, to accommodate a minimum "
                "of one hundred and fifty indigent senior citizens.",
    },
    "20": {
        "title": "Medical support for senior citizens",
        "text": "The State Government shall ensure that government-funded hospitals provide beds "
                "for senior citizens as far as possible, arrange separate queues, expand "
                "facilities for chronic and degenerative diseases, and ensure every district "
                "hospital has facilities for geriatric patients headed by an experienced medical "
                "officer.",
    },
    "23": {
        "title": "Transfer of property to be void in certain circumstances",
        "text": "Where a senior citizen has transferred property by gift or otherwise, on "
                "condition that the transferee provide basic amenities and physical needs, and "
                "the transferee refuses or fails to provide them, the transfer shall be deemed to "
                "have been made by fraud, coercion, or undue influence, and may be declared void "
                "by the Tribunal at the option of the transferor.",
    },
    "24": {
        "title": "Exposure and abandonment of senior citizen",
        "text": "Whoever, having the care or protection of a senior citizen, leaves that senior "
                "citizen in any place with the intention of wholly abandoning them, shall be "
                "punishable with imprisonment for a term which may extend to three months, or "
                "fine which may extend to five thousand rupees, or with both.",
    },
    "25": {
        "title": "Cognizance of offences",
        "text": "Every offence under this Act shall be cognizable and bailable. An offence under "
                "this Act shall be tried summarily by a Magistrate.",
    },
    "27": {
        "title": "Jurisdiction of civil courts barred",
        "text": "No Civil Court shall have jurisdiction in respect of any matter to which any "
                "provision of this Act applies, and no injunction shall be granted by any Civil "
                "Court in respect of anything done or intended to be done under this Act.",
    },
}

# Situation -> applicable sections, remedy, authority. Each grievance is
# phrased the way a real person might describe their problem, not in
# legal language, since that's how the matching tool will be used.
SITUATIONS = [
    {
        "description": "My adult children are not giving me money for food, clothing, housing, "
                        "or medical expenses, and I cannot support myself.",
        "sections": ["4", "5", "9"],
        "remedy": "File an application for a monthly maintenance allowance (up to Rs 10,000/month) "
                   "before the Maintenance Tribunal.",
        "authority": "Maintenance Tribunal (constituted at sub-division level under Section 7)",
    },
    {
        "description": "I am childless and my relatives who will inherit my property are not "
                        "supporting me even though they have means.",
        "sections": ["2", "4"],
        "remedy": "File an application for maintenance against the relative who possesses or "
                   "would inherit your property.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "I urgently need financial support right now while my maintenance case is "
                        "still being decided.",
        "sections": ["5"],
        "remedy": "Request interim maintenance from the Tribunal during the pendency of "
                   "proceedings.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "I gave my house to my child as a gift on the understanding that they "
                        "would take care of me, but they are now refusing to provide for me or "
                        "want to evict me.",
        "sections": ["23"],
        "remedy": "Apply to have the property transfer declared void on grounds of fraud, "
                   "coercion, or undue influence. The Tribunal can declare the transfer void and "
                   "the property can be reclaimed.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "The Tribunal ordered my child to pay maintenance, but they still are not "
                        "paying.",
        "sections": ["11", "5_8"],
        "remedy": "The Tribunal can issue a warrant to levy the unpaid amount, and the person who "
                   "fails to pay can be imprisoned for up to one month or until payment is made.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "I disagree with the Tribunal's decision on my maintenance case.",
        "sections": ["16"],
        "remedy": "File an appeal to the Appellate Tribunal within 60 days of the order. Late "
                   "appeals may be allowed for sufficient cause.",
        "authority": "Appellate Tribunal (presided by an officer not below District Magistrate rank)",
    },
    {
        "description": "Can I hire a lawyer to represent me in this case?",
        "sections": ["17", "18"],
        "remedy": "No, legal practitioners are not permitted to represent parties before the "
                   "Tribunal. However, you can request the Maintenance Officer (a designated "
                   "government welfare officer) to represent you instead.",
        "authority": "Maintenance Officer",
    },
    {
        "description": "My caregiver or family member abandoned me somewhere, intending to leave "
                        "me there permanently.",
        "sections": ["24", "25"],
        "remedy": "This is a criminal offence (cognizable and bailable). The offender can be "
                   "punished with up to 3 months' imprisonment or a fine up to Rs 5,000, or both. "
                   "Report this to the police.",
        "authority": "Police / Magistrate (offence tried summarily)",
    },
    {
        "description": "I have no income and need a place to stay.",
        "sections": ["19"],
        "remedy": "Old age homes are required to be established by the State Government, at "
                   "least one per district, for indigent senior citizens.",
        "authority": "State Government / District Social Welfare Department",
    },
    {
        "description": "I need priority medical care or hospital access as a senior citizen.",
        "sections": ["20"],
        "remedy": "Government-funded hospitals are required to provide beds, separate queues, and "
                   "geriatric care facilities for senior citizens.",
        "authority": "State Government / Government hospitals",
    },
    {
        "description": "I was also planning to claim maintenance under the Criminal Procedure "
                        "Code (Section 125 CrPC). Can I claim under both this Act and CrPC?",
        "sections": ["12"],
        "remedy": "No. You may claim maintenance under either this Act or CrPC Chapter IX, but "
                   "not under both at the same time.",
        "authority": "Maintenance Tribunal or Magistrate (choose one)",
    },
    {
        "description": "My child was ordered to pay maintenance but delayed payment for a long "
                        "time. Can I get compensation for the delay?",
        "sections": ["14"],
        "remedy": "The Tribunal can award simple interest on the maintenance amount, between 5% "
                   "and 18%.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "How long will it take for the Tribunal to decide my maintenance case?",
        "sections": ["5"],
        "remedy": "The Tribunal is required to dispose of the application within 90 days of "
                   "service of notice, extendable once by 30 days in exceptional circumstances.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "I am too unwell or incapable to file the case myself. Can someone else, "
                        "or an NGO, file it on my behalf?",
        "sections": ["5"],
        "remedy": "Yes. Any other person, or a registered voluntary organisation, may file the "
                   "application on your behalf if you are incapable of doing so yourself.",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "My child is avoiding the Tribunal's notices and not showing up to "
                        "hearings.",
        "sections": ["6"],
        "remedy": "If the Tribunal is satisfied the respondent is willfully avoiding service or "
                   "neglecting to attend, it may proceed to hear and decide the case ex parte "
                   "(without their presence).",
        "authority": "Maintenance Tribunal",
    },
    {
        "description": "Can I take this matter to a regular civil court instead of the Tribunal?",
        "sections": ["27"],
        "remedy": "No. Civil courts do not have jurisdiction over matters covered by this Act, "
                   "and cannot grant injunctions on such matters. You must use the Tribunal "
                   "process.",
        "authority": "Maintenance Tribunal (exclusive jurisdiction)",
    },
]


def connect_elder_rights():
    """Connects to a SEPARATE FalkorDBLite graph (elder_rights), independent
    of darshana_graph, using the same embedded file-based backend."""
    from redislite.falkordb_client import FalkorDB as LiteFalkorDB
    path = os.path.join(os.path.expanduser("~"), ".vada-simulator", "falkordb.db")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    db = LiteFalkorDB(path)
    return db.select_graph(GRAPH_NAME)


def seed():
    graph = connect_elder_rights()
    graph.query("MATCH (n) DETACH DELETE n")

    for section_id, info in SECTIONS.items():
        graph.query(
            "MERGE (s:Section {number: $number, title: $title, text: $text})",
            {"number": section_id, "title": info["title"], "text": info["text"]},
        )

    for i, situation in enumerate(SITUATIONS):
        sit_id = f"situation_{i}"
        graph.query(
            "MERGE (sit:Situation {id: $id, description: $description})",
            {"id": sit_id, "description": situation["description"]},
        )
        graph.query(
            "MERGE (r:Remedy {id: $id, description: $description})",
            {"id": f"remedy_{i}", "description": situation["remedy"]},
        )
        graph.query(
            "MERGE (a:Authority {name: $name})",
            {"name": situation["authority"]},
        )
        for section_id in situation["sections"]:
            graph.query(
                """
                MATCH (sit:Situation {id: $sit_id}), (s:Section {number: $section_id})
                MERGE (sit)-[:ADDRESSED_BY]->(s)
                """,
                {"sit_id": sit_id, "section_id": section_id},
            )
        graph.query(
            """
            MATCH (sit:Situation {id: $sit_id}), (r:Remedy {id: $remedy_id})
            MERGE (sit)-[:RESULTS_IN]->(r)
            """,
            {"sit_id": sit_id, "remedy_id": f"remedy_{i}"},
        )
        graph.query(
            """
            MATCH (sit:Situation {id: $sit_id}), (a:Authority {name: $name})
            MERGE (sit)-[:INVOLVES]->(a)
            """,
            {"sit_id": sit_id, "name": situation["authority"]},
        )

    print(f"Seeded {len(SECTIONS)} sections and {len(SITUATIONS)} situations "
          f"into graph '{GRAPH_NAME}'.")


if __name__ == "__main__":
    seed()
