<!-- Owner: Bhumika Gandhi -->
# CivicPulse findings: which zones repair leaks late

Prepared for Rekha Chouhan, Head of Customer Services, Kshipra Jal Seva Limited
Owner: Bhumika Gandhi. Data: complaint register, 1 Nov 2025 to 31 Oct 2026, measured as of 31 Oct 2026 23:59.

## 1. The answer

**Zone 4 and Zone 9 repair leaks late most often.** In Zone 4, 25.0% of leakage complaints (265 of 1,061) were closed after the 24 working hours allowed or were still open past that time, and in Zone 9 it was 24.5% (122 of 497). Every other zone was between 16.0% and 19.9%, and 17.6% taken together. Counted as incidents (one burst main is one incident), the picture is the same: Zone 4 27.2% and Zone 9 25.9%, against 19.0% for the other zones. Across all zones, 1,704 of 9,058 leakage complaints (18.8%) were late, but more than half of those (917) are complaints still shown as open, so the first job is to find out whether those leaks are really still unrepaired.

## 2. How the numbers were worked out

- **Scope:** leakage complaints only (Leakage, Leak, Leakage - Main Line and other spellings mapped to LEAKAGE). Billing and tanker requests are excluded.
- **Time allowed:** 24 working hours. Working hours are 10:00 to 17:30, Monday to Saturday, not counting Madhya Pradesh public holidays (seeds/holidays.csv).
- **Late:** closed after the due time, or still open after the due time on 31 Oct 2026.
- **Clock stop:** the closing date (CLOSE_DT). RESOLVED_DT is not used until open point 1 is answered.
- **Incidents:** complaints of the same type in the same zone and locality, each registered within 6 hours of the previous one, count as one incident. Its clock runs from the first complaint to the last one closed.
- **Data:** 30,602 complaints after duplicates, test rows and rows with a closing date before the registration date were set aside. 371 leakage complaints with no zone are shown as Unallocated.
- **Traceability:** every number comes from a view in report/findings_queries.sql (Q1 to Q8), built on the tables in sql/.

## 3. Findings

### 3.1 Zone 4 and Zone 9 are late about one time in four (Q1)

```mermaid
xychart-beta
    title "Leakage complaints closed late or overdue, % by zone"
    x-axis ["Z4", "Z9", "Z7B", "Z7A", "Z10", "Unallocated", "Z6", "Z12", "Z2", "Z7", "Z1", "Z8", "Z5", "Z3", "Z11"]
    y-axis "% late" 0 --> 30
    bar [25.0, 24.5, 19.9, 19.7, 18.4, 18.3, 17.9, 17.8, 17.5, 17.4, 17.2, 16.8, 16.7, 16.7, 16.0]
```

```mermaid
xychart-beta
    title "Leakage incidents closed late or overdue, % by zone"
    x-axis ["Z4", "Z9", "Z7B", "Z7A", "Z10", "Z6", "Unallocated", "Z12", "Z7", "Z2", "Z1", "Z8", "Z3", "Z5", "Z11"]
    y-axis "% late" 0 --> 30
    bar [27.2, 25.9, 22.0, 20.6, 19.9, 19.8, 19.3, 19.1, 19.1, 18.8, 18.8, 18.5, 18.4, 17.9, 16.5]
```

| Zone | Complaints | Late | % late | Incidents | Late incidents | % late (incidents) | 90th pct working hrs to close |
|---|---|---|---|---|---|---|---|
| Z4 | 1061 | 265 | 25.0 | 938 | 255 | 27.2 | 36.9 |
| Z9 | 497 | 122 | 24.5 | 467 | 121 | 25.9 | 30.0 |
| Z7B | 413 | 82 | 19.9 | 372 | 82 | 22.0 | 28.4 |
| Z7A | 371 | 73 | 19.7 | 354 | 73 | 20.6 | 22.5 |
| Z10 | 738 | 136 | 18.4 | 667 | 133 | 19.9 | 22.5 |
| Unallocated | 371 | 68 | 18.3 | 352 | 68 | 19.3 | 22.5 |
| Z6 | 609 | 109 | 17.9 | 546 | 108 | 19.8 | 22.5 |
| Z12 | 680 | 121 | 17.8 | 622 | 119 | 19.1 | 22.5 |
| Z2 | 650 | 114 | 17.5 | 600 | 113 | 18.8 | 22.5 |
| Z7 | 397 | 69 | 17.4 | 356 | 68 | 19.1 | 22.5 |
| Z1 | 664 | 114 | 17.2 | 606 | 114 | 18.8 | 22.5 |
| Z8 | 703 | 118 | 16.8 | 638 | 118 | 18.5 | 22.5 |
| Z5 | 522 | 87 | 16.7 | 486 | 87 | 17.9 | 22.2 |
| Z3 | 768 | 128 | 16.7 | 694 | 128 | 18.4 | 22.5 |
| Z11 | 614 | 98 | 16.0 | 576 | 95 | 16.5 | 22.5 |

Zone 4 also handles the most leakage complaints (1,061, 12% of all leakage), so its lateness affects the most customers. Its slowest 10% of repairs took 36.9 working hours or more, against 22.5 in most zones.

### 3.2 This is a steady pattern, not one bad month (Q6)

```mermaid
xychart-beta
    title "Monthly % late: Zone 4 (top line), Zone 9, all other zones (bottom line)"
    x-axis ["25-11", "25-12", "26-01", "26-02", "26-03", "26-04", "26-05", "26-06", "26-07", "26-08", "26-09", "26-10"]
    y-axis "% late" 0 --> 40
    line [21.5, 28.8, 22.2, 24.3, 17.9, 17.8, 28.9, 28.3, 30.3, 19.0, 25.6, 31.2]
    line [27.6, 25.0, 15.4, 34.2, 10.5, 21.2, 30.2, 25.5, 29.6, 26.2, 18.5, 22.5]
    line [15.6, 15.7, 16.1, 20.1, 16.0, 20.7, 15.7, 20.7, 17.2, 18.2, 16.6, 17.2]
```

Zone 4 was above the other zones in 11 of 12 months and Zone 9 in 10 of 12. Zone 4 has been at 25% or above in five of the last six months, reaching 31.2% in October 2026.

### 3.3 More than half of late leaks are still shown as open (Q3, Q7)

Of the 1,704 late leakage complaints, 787 were closed late and 917 are still open past their due time. 861 of the open ones were registered more than 30 days before 31 Oct 2026. Zone 4 has the largest open backlog (102 overdue), followed by Zone 10 (86).

```mermaid
xychart-beta
    title "Leakage complaints still open and past due on 31 Oct 2026"
    x-axis ["Z4", "Z10", "Z8", "Z3", "Z6", "Z2", "Z12", "Z1", "Z9", "Z11", "Z5", "Z7A", "Z7B", "Unallocated", "Z7"]
    y-axis "complaints" 0 --> 120
    bar [102, 86, 73, 72, 72, 71, 67, 66, 58, 57, 53, 42, 42, 37, 34]
```

### 3.4 When a leak is late, it is usually more than a working day late (Q4)

Of the 787 leaks closed late, most missed the target by more than one working day (7.5 hours). Zone 4 had 109 such repairs, far more than any other zone.

```mermaid
xychart-beta
    title "Closed-late leakage complaints more than 1 working day late"
    x-axis ["Z4", "Z9", "Z1", "Z10", "Z7B", "Z7", "Z12", "Z11", "Z3", "Z2", "Z8", "Z5", "Z6", "Z7A", "Unallocated"]
    y-axis "complaints" 0 --> 120
    bar [109, 43, 33, 31, 29, 29, 29, 28, 27, 26, 24, 21, 21, 17, 16]
```

### 3.5 The same leakage figures in your monthly return columns (Q8)

This table uses the columns of KJSL's Monthly Return of Consumer Complaints, so the figures can be checked against the return. On the form, Late means closed after the time allowed and Pending means still open, so Registered = Within time + Late + Pending. In sections 3.1 to 3.4, "late" also counts pending complaints that are past their due time, which is why those percentages are higher. 917 of the 923 pending leaks were already past due on 31 Oct 2026.

| Zone | Registered | Within time | Late | Pending | % within time |
|---|---|---|---|---|---|
| Zone 9 | 497 | 375 | 65 | 57 | 75 |
| Zone 4 | 1,061 | 795 | 167 | 99 | 75 |
| Zone 7B | 413 | 331 | 41 | 41 | 80 |
| Zone 7A | 371 | 298 | 31 | 42 | 80 |
| **All zones** | 9,058 | 7,348 | 787 | 923 | 81 |
| Zone 10 | 738 | 601 | 51 | 86 | 81 |
| Unallocated | 371 | 302 | 31 | 38 | 81 |
| Zone 12 | 680 | 559 | 55 | 66 | 82 |
| Zone 6 | 609 | 499 | 37 | 73 | 82 |
| Zone 2 | 650 | 535 | 44 | 71 | 82 |
| Zone 8 | 703 | 585 | 45 | 73 | 83 |
| Zone 1 | 664 | 550 | 48 | 66 | 83 |
| Zone 7 | 397 | 328 | 35 | 34 | 83 |
| Zone 5 | 522 | 434 | 34 | 54 | 83 |
| Zone 3 | 768 | 640 | 60 | 68 | 83 |
| Zone 11 | 614 | 516 | 43 | 55 | 84 |

Zones 4 and 9 close 75% of leaks within time, against 80% to 84% in every other zone. The return says figures once filed are not revised, which is another reason to clean up the pending complaints (recommendation 2) before a month is filed.

## 4. Recommendations

1. **Put Zone 4 and Zone 9 on a daily leak review.** Each morning, list every leakage complaint in these zones that has used 16 of its 24 working hours and assign a crew. Aim to bring both zones down to the other zones' 17.6% within three months, and check progress in this dashboard each month.
2. **Clean up the 917 open overdue leaks before the regulator return.** 861 of them are more than 30 days old. Ask zone offices to confirm each one: close it with the true repair date if the leak was fixed, or escalate it if it was not. Until then, the regulator figures overstate or understate lateness by an unknown amount.
3. **Confirm the open points that change these numbers.** Before the figures are sent to the regulator, KJSL should confirm: whether the clock stops at CLOSE_DT or RESOLVED_DT (open point 1), whether Zone 7, 7A and 7B are one zone, and the official holiday list, including the lunar festival dates.

## 5. Limits

- Lunar holiday dates (Id-ul-Fitr, Bakrid, Muharram, Milad-un-Nabi) are taken from published MP holiday lists and may move by a day.
- The incident rule (same type, zone and locality, within 6 hours) is a documented choice awaiting client agreement.
- Open complaints are measured up to 31 Oct 2026 23:59. A later register may close some of them with earlier dates.
