```mermaid
---
config:
  theme: forest
  weekday: thursday
  gantt:
    leftPadding: 200

---
gantt
    title A Gantt Diagram
    dateFormat  YYYY-MM-DD
    tickInterval 1week
    weekday thursday
    todayMarker off


    section Preliminary study
    Reflection on the subject : a1, 2025-09-04, 7d
    Gantt_Diagram: a2, 2025-09-11, 2d
    
    section General design
    Reflection on diagrams                  : g1, 2025-09-04  , 1d
    Realization of a class diagram          : after g1, 7d
    Realization of an activity diagram      : after g1, 7d
    Realization of a physical data model    : 2025-09-11, 7d
    Realization of a flowchart       : 2025-09-11, 7d
    Analysis report submission              : crit, milestone, 2025-09-27, 0d

    section Software development and validation
    Creation of the git repository          : s1, 2025-09-04, 1d
    Getting familiar with the API           : 2025-09-04, 1d
    Coding the embedding                    : 2025-09-11, 3d
    Creation of the database                : s2, 2025-09-18  , 2d
    Formatting of results                   : 2025-09-18, 2025-09-25
    Coding of basic features                : s3, after s2, 2025-10-16
    Coding of additional features           : after s3, 2025-11-13
    Coding of tests                         : after s2, 2025-11-13

    section Deliverables
    Writing of the report                   : r1, 2025-11-06, 14d
    Proofreading and corrections            : after r1, until r2
    Submission of the final report and code : crit, milestone, r2, 2025-11-22, 0d
    Creation of the presentation slides     : after r2, 2d
    Training for the oral presentation      : after r2, until r3
    Oral Presentation                       : crit, milestone, r3, 2025-12-10, 2m
