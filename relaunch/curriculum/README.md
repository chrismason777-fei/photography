# Portrait Relaunch curriculum

This private, text-only curriculum supports an experienced photographer returning to personal portraiture in January 2027. Its aim is practical confidence, repeatable portrait-making, a credible portfolio, and an evidence-led assessment of whether a portrait service could earn income. The preferred identity is artistic personal portraiture focused on character, identity and authentic expression. Demand has not been established.

## Files and structure

- `programmes.json` holds six programmes, 18 modules and independently schedulable activities. Each activity has an ID, objective, prerequisites, instructions, assessment, evidence and provenance.
- `posing-playbook.json` holds six base families, pose variations, verbal cues and valid next-pose links. It is a companion for choosing the next direction, not a list to memorise.
- `initial-action-plan.json` proposes flexible travel preparation and practice groups from 4 January 2027. Suggested windows are not deadlines.
- `source-register.md` identifies source material, conflicts and validation needs.
- `curriculum-review.md` records coverage and unresolved decisions.

IDs are stable within this initial version: `P01`–`P06` are programmes, `Pxx-Mxx` modules, `Pxx-Axx` activities, `POSE-*` poses, `DIR-*` direction frameworks, and `SRC-*` source references. New entries should receive new IDs rather than recycling an old one. The JSON is UTF-8 and independent of any frontend framework.

## How to use it

Choose an activity by current need, environment and prerequisites. Record each attempt separately with its date, evidence references, observations, and the three independent assessments below. Repeat an activity when a new attempt would reveal progress. A photographer may demonstrate an experienced skill directly without working through introductory activities.

| Record | Allowed values | Meaning |
|---|---|---|
| Activity progress | `planned`, `in_progress`, `completed` | Whether the session was done. |
| Demonstrated competence | `unassessed`, `needs_further_practice`, `satisfactory`, `confident_and_repeatable` | What the retained evidence shows. |
| Personal confidence | `unassessed`, `low`, `moderate`, `high` | How the photographer feels about repeating it. |

Completion does not set competence or confidence. Retain prior attempts and observations. Portfolio readiness and commercial readiness are separate manual `undecided`, `ready` or `not_ready` decisions with reasons and evidence; neither is calculated from counts. Subject experience and photographic results should also be assessed separately.

## Source hierarchy and status

The original mentorship notes take priority for what was actually demonstrated and observed. The detailed Day 2 guide and Studio cheat sheet provide summaries. Editing Updated Volumes 1, 2, 3 and 5 provide instructional explanations; EditingVersion 3 Modules 1–8 are the current procedural foundation. Knowledge Base v1.1 supplies provisional quality guidance. Tracker prompts identify preparation work. `source-register.md` details conflicts and missing evidence.

Each activity distinguishes `content_origin` (`adapted_source`, `new_instruction`, or `requires_external_research`) from `validation_status` (`unvalidated`, `requires_image_validation`, `requires_equipment_verification`, `requires_software_verification`, or `requires_external_research`). These statuses describe the curriculum content, not the photographer's skill. External research activities must record current sources rather than assuming a Singapore market, prices, demand or legal requirements.

## Equipment, software and privacy

Home flash work assumes one existing conventional flash, one stand and one softbox. Whether the camera can fire that flash, and how the flash mounts to the stand and softbox, must be verified before an exercise. No second light, reflector, trigger, high-speed sync or purchase is assumed. Rented-studio strobes and triggers are a separate learning environment. Lightroom Classic is the primary editor; Affinity is optional and its specific techniques require testing. Photoshop is not required.

For editing exercises, PorkSSD is authoritative working storage and Disk_A is backup storage, never working overflow. This curriculum changes neither drive. It contains no client or mentorship images, names, private tracker records or publication permission. Any future public deployment needs an explicit rights and privacy review before displaying photographs or practice records.
