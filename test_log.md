# Phase 9 — Test Log (copy results into Report §9.2 table)

Testers: classmates, family members, teacher (blindfolded trials to simulate screen-free use).
Do NOT explain the exact commands in advance — watch where users hesitate.
Remove real phone numbers/names before putting results in the report (privacy, §7.2).

| # | Test Task | Say This | What Happened | Observation / Issue Noted | Time (s) |
|---|-----------|----------|---------------|---------------------------|----------|
| 1 | Open Wikipedia by voice | "Open Wikipedia" | | | |
| 2 | Open YouTube by voice | "Open YouTube" | | | |
| 3 | Topic search | "Search for black holes on Wikipedia" | | | |
| 4 | Send WhatsApp message | "Send WhatsApp message to <saved contact name or 10 digits> saying I will be late today" | | assistant must read the message back before you confirm | |
| 5 | Slow speaker / paused mid-number | same as 4, pausing mid-number | | pause_threshold should hold at 1.2 s | |
| 6 | General question | "Why is the sky blue?" | | answer must be 2–4 sentences | |
| 7 | Long question | "Explain how gravity works" | | long spoken paragraph feels tiring? | |
| 8 | Communication aid | "Communication mode" → type 1 / own text | | quick phrases suggested by testers | |
| 9 | Not heard | stay silent 12 s | | clear error prompt expected | |
| 10 | Accent / speed bias check | same commands with 2–3 different voices | | fairness check (§7.2) | |
| 11 | Exit | "Exit" | | clean goodbye, loop ends | |

## Five cookbook feedback questions (ask every tester)
1. What were you thinking as you used this tool?
2. How did it make you feel?
3. What confused you?
4. What surprised you?
5. What do you wish the tool would do, and why?

## Refinement decision
- **Act on Now:** anything about pause time, answer length, unclear errors → fix, re-test, and write it into Report §9.4.
- **Leave for Later:** Hindi/regional languages, wearable integration, wider disability-group testing → Report §9.4 future scope.
