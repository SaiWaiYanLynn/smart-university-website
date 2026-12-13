# Evaluation, scripted brain

Date: 2026-12-13. Model: none, fixed rules. Demo clock: Tuesday 15 December 2026.

Sample: routing 30 of 100. The sample has the same share of every tool.

## Routing

Correct choice of tool: **77 percent (23 of 30)**. Target 90 percent: not reached.
Correct arguments, where the tool was right and the message names a value: 100 percent (5 of 5).

| Correct tool | Messages | Correct |
|---|---|---|
| find_free_rooms | 2 | 1 |
| list_unpaid_students | 2 | 2 |
| my_balance | 2 | 2 |
| my_bookings | 2 | 1 |
| my_grades | 2 | 1 |
| my_loans | 2 | 2 |
| my_requests | 2 | 1 |
| my_timetable | 2 | 1 |
| none | 2 | 2 |
| propose_cancel_booking | 2 | 2 |
| propose_record_payment | 2 | 2 |
| propose_renew_loan | 2 | 1 |
| propose_request | 2 | 2 |
| propose_send_reminders | 2 | 1 |
| search_handbook | 1 | 1 |
| search_library | 1 | 1 |

Misses:

| Id | Message | Expected | Got |
|---|---|---|---|
| R056 | how am I doing this semester? | my_grades | search_handbook  |
| R044 | has my certificate request been approved yet? | my_requests | propose_request  |
| R089 | please notify students with open fees | propose_send_reminders | none  |
| R005 | Show me rooms available for 8 people on 22 December | find_free_rooms | none  |
| R010 | Do I have any upcoming room bookings? | my_bookings | none  |
| R051 | do I have class on Friday? | my_timetable | none  |
| R072 | extend the due date for my library book | propose_renew_loan | my_loans  |

## How to read this

The messages were written before the scores were known, and the assistant was not changed to fit them. The checker is automatic: it compares the choice of the brain with the label. The labels were written by the developer with Claude Code and have not been confirmed by a second person yet. A second rater has not scored the set.
