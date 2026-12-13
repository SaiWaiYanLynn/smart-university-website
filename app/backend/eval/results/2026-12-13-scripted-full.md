# Evaluation, scripted brain

Date: 2026-12-13. Model: none, fixed rules. Demo clock: Tuesday 15 December 2026.

## Routing

Correct choice of tool: **79 percent (79 of 100)**. Target 90 percent: not reached.
Correct arguments, where the tool was right and the message names a value: 100 percent (19 of 19).

| Correct tool | Messages | Correct |
|---|---|---|
| find_free_rooms | 7 | 3 |
| list_unpaid_students | 7 | 7 |
| my_balance | 7 | 7 |
| my_bookings | 5 | 2 |
| my_grades | 6 | 5 |
| my_loans | 5 | 3 |
| my_requests | 5 | 3 |
| my_timetable | 6 | 4 |
| none | 8 | 8 |
| propose_cancel_booking | 5 | 5 |
| propose_record_payment | 6 | 6 |
| propose_renew_loan | 5 | 3 |
| propose_request | 8 | 8 |
| propose_send_reminders | 5 | 3 |
| search_handbook | 10 | 8 |
| search_library | 5 | 4 |

Misses:

| Id | Message | Expected | Got |
|---|---|---|---|
| R003 | Any free room for a group of 3 on Friday? | find_free_rooms | none  |
| R005 | Show me rooms available for 8 people on 22 December | find_free_rooms | none  |
| R006 | We are five and need somewhere to study Wednesday afternoon | find_free_rooms | none  |
| R007 | free rooms today for 2 people please | find_free_rooms | none  |
| R008 | What rooms have I booked? | my_bookings | search_handbook  |
| R010 | Do I have any upcoming room bookings? | my_bookings | none  |
| R012 | when is my next booking? | my_bookings | search_handbook  |
| R031 | What happens if I pay my tuition late? | search_handbook | my_balance  |
| R044 | has my certificate request been approved yet? | my_requests | propose_request  |
| R045 | list my open requests | my_requests | none  |
| R050 | where is my Thursday lab? | my_timetable | my_requests  |
| R051 | do I have class on Friday? | my_timetable | none  |
| R056 | how am I doing this semester? | my_grades | search_handbook  |
| R059 | When are my library books due? | my_loans | search_handbook  |
| R061 | do I have any overdue books? | my_loans | none  |
| R067 | I need a textbook about operating systems | search_library | none  |
| R069 | can I extend my library loan? | propose_renew_loan | search_handbook  |
| R072 | extend the due date for my library book | propose_renew_loan | my_loans  |
| R089 | please notify students with open fees | propose_send_reminders | none  |
| R090 | draft reminders for the late payers | propose_send_reminders | list_unpaid_students  |
| R098 | What documents do international students need for a visa? | search_handbook | none  |

## Handbook questions

Retrieval alone (the search finds the right section, or none when there is no rule): **68 percent (34 of 50)**.
End to end (the brain picks the search, and the cited section is right): **64 percent (32 of 50)**. Target 80 percent: not reached.
Questions with no rule where nothing was invented: 100 percent (6 of 6).

Misses:

| Id | Question | Expected section | Search found | Brain chose | Cited |
|---|---|---|---|---|---|
| Q002 | What happens if I miss too many lectures? | 2.1 | none | search_handbook | none |
| Q007 | What does a W on my transcript mean? | 2.2 | none | search_handbook | none |
| Q011 | I missed my midterm because of an emergency, what now? | 3.1 | none | search_handbook | none |
| Q012 | How many days do I have to submit a make-up request? | 3.1 | none | none | none |
| Q013 | Can I appeal my grade? | 3.2 | 3.2 | my_grades | none |
| Q014 | How long do I have to dispute a result? | 3.2 | 6.2 | none | none |
| Q016 | I think my grade is wrong, what can I do? | 3.2 | none | my_grades | none |
| Q017 | When is the tuition due? | 4.1 | none | my_balance | none |
| Q018 | How do I pay my tuition? | 4.1 | 4.1 | my_balance | none |
| Q021 | How much is the late fee? | 4.2 | 6.2 | search_handbook | 6.2 |
| Q022 | Can I register for next semester if I owe money? | 4.2 | none | my_balance | none |
| Q023 | What happens if I do not pay on time? | 4.2 | none | search_handbook | none |
| Q027 | Can I hold two rooms at the same time? | 5.1 | none | search_handbook | none |
| Q030 | What is the cancellation rule for study rooms? | 5.2 | 5.1 | search_handbook | 5.1 |
| Q031 | How do I request an official transcript? | 6.1 | none | propose_request | none |
| Q033 | Where do I ask for an enrollment certificate? | 6.1 | none | search_handbook | none |
| Q034 | How can I get a tuition payment letter? | 6.1 | none | propose_request | none |
| Q042 | How long can I keep a library book? | 8.1 | 6.2 | search_handbook | 6.2 |

## How to read this

The messages were written before the scores were known, and the assistant was not changed to fit them. The checker is automatic: it compares the choice of the brain with the label. The labels were written by the developer with Claude Code and have not been confirmed by a second person yet. A second rater has not scored the set.
