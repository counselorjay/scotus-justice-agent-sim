from __future__ import annotations


def guidance_for_issue_tags(issue_tags: list[str] | None) -> str:
    tags = {tag.lower() for tag in issue_tags or []}
    guidance = []
    if {"personal jurisdiction", "corporate registration"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Personal-jurisdiction registration-consent caution:",
                    "- This case family can fracture normal ideological blocs.",
                    "- Distinguish modern general-jurisdiction doctrine from historical consent doctrine.",
                    "- Weigh Pennsylvania Fire and historical consent/waiver arguments separately from International Shoe, Goodyear, and Daimler.",
                    "- Do not assume the business defendant wins simply because modern at-home doctrine limits general jurisdiction.",
                    "- Do not assume the plaintiff wins simply because access-to-court values are present.",
                    "- History/originalist and anti-modern-balancing reasoning can favor the plaintiff if the justice treats registration consent as historically valid.",
                    "- Precedent/coherence reasoning can favor the company if the justice treats consent-by-registration as incompatible with modern at-home doctrine.",
                    "- A justice can favor the plaintiff on the due process question while still worrying separately about dormant Commerce Clause limits.",
                ]
            )
        )
    if {"statutory interpretation", "agency", "criminal law"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Agency/criminal statutory-purpose caution:",
                    "- This case family can split textualist mechanics from functional statutory purpose.",
                    "- Do not assume every justice who uses text or lenity favors the challenger.",
                    "- For pragmatic liberal textualists, ask whether the statutory scheme, public-safety purpose, and regulatory context support the government.",
                    "- For justices attentive to agency implementation, ask whether the agency is applying a statute to a close technological substitute rather than expanding criminal liability from scratch.",
                    "- For rule-of-lenity reasoning, ask whether ambiguity remains after ordinary meaning, context, and statutory purpose are considered.",
                    "- Treat the government side as plausible for justices who read the provision functionally to prevent evasion of the statutory category.",
                ]
            )
        )
    if {"statutory interpretation", "criminal law", "obstruction"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Criminal obstruction statutory-purpose caution:",
                    "- This case family can split narrow evidence-impairment readings from broader official-proceeding obstruction readings.",
                    "- Do not assume every textualist or criminal-law-sensitive justice favors the defendant.",
                    "- Ask whether the surrounding statutory provisions narrow the residual obstruction clause or merely illustrate one way obstruction occurs.",
                    "- For pragmatic liberal textualists, ask whether statutory context, congressional purpose, and official-proceeding protection support the government.",
                    "- For rule-of-lenity reasoning, ask whether ambiguity remains after text, structure, and context are considered.",
                    "- Treat the government side as plausible for justices who read the residual clause as covering serious interference with official proceedings beyond evidence impairment.",
                ]
            )
        )
    if {"criminal law", "restitution", "ex post facto"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Criminal restitution Ex Post Facto caution:",
                    "- Do not classify restitution as non-penal only because it compensates victims.",
                    "- Ask whether the obligation is imposed in a criminal judgment, triggered by conviction, and enforced as part of sentencing.",
                    "- For Ex Post Facto analysis, criminal-sentencing context and punitive effect can favor treating later restitution obligations as penal.",
                    "- Separate ordinary civil-remedy labels from whether retroactive application increases punishment for a completed offense.",
                    "- Treat the defendant side as plausible when the statute retroactively adds a mandatory criminal-judgment consequence.",
                ]
            )
        )
    if {"statutory interpretation", "veterans benefits"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Veterans-benefits statutory entitlement caution:",
                    "- Do not assume the government wins merely because an agency administers the benefits program.",
                    "- Pay close attention to whether two statutory benefit schemes create separate earned entitlements rather than a single capped pool.",
                    "- Liberal purposive reasoning and textual veteran-protective canons may favor the veteran.",
                    "- Some textualist justices may also favor the veteran when the statutory sequence and cross-references preserve separately accrued benefits.",
                    "- Treat agency efficiency and anti-duplication arguments as plausible but not decisive unless the text clearly imposes that limit.",
                ]
            )
        )
    if {"statutory interpretation", "bank secrecy act"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Civil-penalty unit-of-violation caution:",
                    "- Identify whether the statute penalizes one failure to file a compliant report or each unreported account.",
                    "- Do not assume pro-government enforcement arguments control if the text defines the legal duty at the report level.",
                    "- Textualist and lenity-adjacent reasoning can favor the regulated party in civil penalty cases when the penalty trigger is ambiguous.",
                    "- Separate willful-violation intuitions from the nonwillful statutory question when the case concerns nonwillful reporting failures.",
                ]
            )
        )
    if {"civil procedure", "erie", "hanna", "federal rules"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Erie/Hanna Federal Rules caution:",
                    "- Do not treat a state procedural gatekeeping rule as controlling merely because the state calls it substantive.",
                    "- Ask first whether a valid Federal Rule directly answers the filing, pleading, dismissal, or timing question.",
                    "- When the Federal Rules occupy the procedural issue, Hanna and Shady Grove reasoning can favor the federal-court plaintiff even in diversity.",
                    "- Separate the state's malpractice-screening policy from whether the Rules Enabling Act permits the federal rule to govern procedure.",
                    "- Treat the plaintiff side as plausible when the state rule adds a filing prerequisite that conflicts with federal pleading and dismissal practice.",
                ]
            )
        )
    if {"federal rules", "shady grove", "rules enabling act", "pleading standards"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Federal Rules direct-collision caution:",
                    "- Frame the issue as a federal pleading and filing-gate question, not as a policy judgment about malpractice screening.",
                    "- Ask whether Federal Rules 8, 9, 11, 12, and 56 already occupy the federal system for pleading, certifying, dismissing, and testing complaints.",
                    "- A state rule that mandates dismissal for failure to attach an expert affidavit can conflict with the Federal Rules' calibrated pleading and dismissal scheme.",
                    "- Hanna and Shady Grove can require applying a valid Federal Rule even when the state rule reflects substantive state policy in state court.",
                    "- Treat the federal-court plaintiff side as especially plausible for textualist and institutionalist justices when state law would alter nationally uniform federal pleading mechanics.",
                ]
            )
        )
    if {"civil procedure", "removal", "diversity jurisdiction", "fraudulent joinder"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Removal/diversity jurisdiction caution:",
                    "- Do not treat final-judgment preservation as controlling if the federal court lacked original diversity jurisdiction.",
                    "- Separate curable procedural removal defects from a nondiverse defendant who was not fraudulently joined.",
                    "- If the plaintiff stated a viable claim against the nondiverse in-state defendant, complete diversity may fail from the start.",
                    "- Later trial-stage efficiency concerns do not necessarily cure a true subject-matter jurisdiction defect.",
                    "- Treat the remand/vacatur side as plausible when improper-joinder analysis shows the federal court should not have retained the case.",
                ]
            )
        )
    if {"free speech", "professional speech", "nifla"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Professional-speech First Amendment caution:",
                    "- Do not treat licensed counseling as ordinary conduct without asking whether the rule targets what the counselor may say.",
                    "- NIFLA-style reasoning is skeptical of a broad professional-speech category receiving only deferential review.",
                    "- Talk therapy often operates through words, so message-based limits can trigger content or viewpoint concerns.",
                    "- Religious or conscience-linked counseling goals can strengthen the speech-first framing even when the case is not solely a Free Exercise claim.",
                    "- Treat the counselor side as plausible when the rule restricts counseling messages or client goals rather than only nonexpressive treatment conduct.",
                ]
            )
        )
    if {"cumulative convictions", "double counting", "unit of prosecution"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Cumulative-conviction statutory-structure caution:",
                    "- Do not let serious criminal facts substitute for the statutory multiple-punishment analysis.",
                    "- Ask whether the same act, victim, weapon use, or predicate offense is being counted twice across overlapping provisions.",
                    "- Blockburger separate-elements analysis matters, but clear congressional authorization is still central for cumulative punishment.",
                    "- Merger, lesser-included-offense, unit-of-prosecution, and lenity-adjacent concerns can favor the defendant even when the conduct is grave.",
                    "- Treat the defendant side as plausible when the government seeks two convictions from one indivisible criminal act without a clear statutory command.",
                ]
            )
        )
    if {"aedpa", "successive petitions", "section 2255"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "AEDPA successive-petition caution:",
                    "- Separate sympathy for the underlying conviction challenge from the jurisdictional gatekeeping question.",
                    "- Ask whether Congress made authorization denials nonreviewable or tightly channeled through the courts of appeals.",
                    "- AEDPA finality and repetitive-collateral-attack limits can favor the government even when the underlying statutory claim is serious.",
                    "- Textual distinctions between state habeas and federal Section 2255 can favor the prisoner only if the relevant bar does not clearly cross-apply.",
                    "- Treat the government side as plausible for justices who emphasize formal jurisdictional limits, finality, and gatekeeping structure.",
                ]
            )
        )
    if {"sixth amendment", "right to counsel", "ongoing testimony"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Limited no-conferral trial-management caution:",
                    "- Distinguish a total denial of counsel from a narrower order limiting discussion of ongoing testimony.",
                    "- Ask whether counsel remained available for other trial matters during the recess.",
                    "- Geders/Perry-style reasoning can permit testimony-specific anti-coaching limits while forbidding broad consultation bans.",
                    "- Mid-testimony restrictions can serve truth-seeking and cross-examination integrity without denying counsel generally.",
                    "- Treat the state side as plausible when the order is tailored to ongoing testimony rather than all overnight attorney-client communication.",
                ]
            )
        )
    if {"statutory interpretation", "labor employment"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Employment statutory-threshold caution:",
                    "- Do not infer that employee-protective purpose alone decides the statutory question.",
                    "- For exemption and burden-of-proof disputes, ask whether Congress clearly required a heightened burden; absent clear text, ordinary civil preponderance rules may favor the employer.",
                    "- For disability-benefit disputes, ask whether the claimant satisfies the statute's threshold definition at the relevant time, such as being a qualified individual able to perform the job when the challenged benefit term applies.",
                    "- Liberal and pragmatic reasoning can still favor the employer or municipality when the statutory threshold is textual and generally applicable.",
                    "- Conservative textualist reasoning can also favor the employee when the statutory text squarely preserves the employee's entitlement, so do not use ideology alone.",
                ]
            )
        )
    if {"immigration", "judicial review"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Immigration judicial-review preclusion caution:",
                    "- Do not assume sympathy for the noncitizen or petitioner controls the reviewability question.",
                    "- Ask whether the statute commits the relevant revocation or enforcement decision to agency discretion, even if the agency considered predicate criteria.",
                    "- Liberal administrative-law reasoning can favor the government when Congress clearly channels or precludes review of discretionary immigration decisions.",
                    "- Textualist reasoning can also favor review only if the challenged action is genuinely nondiscretionary under the statute.",
                ]
            )
        )
    if {"section 1983", "exhaustion"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Section 1983 exhaustion caution:",
                    "- Start from Patsy-style resistance to imposing exhaustion requirements on Section 1983 plaintiffs absent clear congressional command.",
                    "- Do not treat state administrative expertise or orderly procedure alone as enough to require exhaustion.",
                    "- Liberal access-to-court reasoning often favors the Section 1983 plaintiff.",
                    "- Conservative procedural reasoning can still favor the state actor when jurisdictional or remedial-channeling limits are textually clear.",
                ]
            )
        )
    if "dormant commerce clause" in tags:
        guidance.append(
            "\n".join(
                [
                    "Dormant Commerce Clause fragmentation caution:",
                    "- Do not assume ordinary conservative/liberal blocs map cleanly onto dormant Commerce Clause challenges.",
                    "- Separate extraterritoriality theory from Pike balancing and from moral/public-health regulatory authority.",
                    "- Some originalist or anti-judge-made-doctrine reasoning may reject broad dormant Commerce Clause limits and favor the state regulator.",
                    "- Some pro-business or anti-extraterritoriality reasoning may favor the regulated industry challenger.",
                    "- Attend to whether the challenge asks the Court to constitutionalize a broad anti-extraterritoriality rule for in-state sales conditions.",
                ]
            )
        )
    if {"elections", "standing", "candidate standing"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Candidate election-standing caution:",
                    "- Do not treat candidate standing as identical to generalized voter standing.",
                    "- Campaign-monitoring costs can be concrete when the challenged election rule predictably extends the campaign's counting-period obligations.",
                    "- Candidate plaintiffs may have a particularized competitive or resource injury even when voter plaintiffs would face a generalized grievance problem.",
                    "- Separate the Article III injury question from whether the challenged ballot-receipt rule is lawful on the merits.",
                    "- Treat the candidate side as plausible when the alleged injury is campaign-specific expenditure or competitive burden rather than abstract vote dilution.",
                ]
            )
        )
    if {"administrative law", "statute of limitations"} <= tags:
        guidance.append(
            "\n".join(
                [
                    "Administrative-law limitations-accrual caution:",
                    "- Distinguish individual injury accrual from agency action publication date.",
                    "- Textualist/private-right reasoning may favor allowing a newly injured plaintiff to sue when its own claim first accrues.",
                    "- Agency-finality and regulatory-repose reasoning may favor the government when reopening old rules would destabilize settled programs.",
                    "- Do not assume all administrative-law skepticism favors the challenger; some justices give weight to finality, repose, and institutional consequences.",
                ]
            )
        )
    return "\n\n".join(guidance)
