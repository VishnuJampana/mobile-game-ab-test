# Interview prep for this project

Answers are short on purpose. Practice saying them out loud in under a minute.

**1. Walk me through this project.**
A game studio tested moving its first gate from level 30 to level 40. I defined the primary metric and decision rule up front, checked the split was healthy, tested 7-day retention, and found the later gate lowered it by 0.82 points, so the recommendation was to keep it at level 30.

**2. Why 7-day retention as the primary metric?**
It is closer to long-term engagement than day 1, and picking one primary metric avoids fishing for a significant result across many metrics.

**3. What is sample ratio mismatch and what did you find?**
It is when the group sizes differ from the planned split more than chance allows, which signals broken assignment or logging. I got p = 0.009: a mild imbalance below the 0.001 alarm line. I proceeded but flagged it in the memo.

**4. Why a two-sided test?**
Either direction was plausible, and a one-sided test would hide a harmful effect.

**5. Why did you correct alpha for the secondary metrics?**
Testing several metrics raises the chance of a false positive. I split 0.05 across the two secondary metrics (Bonferroni).

**6. The result is -0.82 pp. Is that big?**
It is a 4.3% relative drop. For a game with many players, that compounds into real lost players, but without revenue data I cannot say whether the gate earns it back.

**7. What does the confidence interval tell you that the p-value does not?**
The size and precision of the effect: the true drop is plausibly between 0.31 and 1.33 points.

**8. Why did you cap rounds?**
One player logged 49,854 rounds, which would dominate an average. I capped at the 99.9th percentile for the rounds metric only; retention is unaffected by outliers.

**9. Why is the engagement-bucket table "descriptive only"?**
Rounds happen after the gate is shown, so grouping by rounds conditions on an outcome and cannot support a causal claim.

**10. How do you know your statistics code is right?**
Tests include an A/A simulation (identical groups should be flagged about 5% of the time) and a power simulation that checks the sample-size formula.

**11. What would you do if the result had been "no significant difference"?**
Report the minimum detectable effect. Here it is 0.74 pp, so a smaller true effect could still exist and I would say so.

**12. What would you do next?**
Get revenue per player for both groups, because the decision hinges on whether the retention loss costs more than the gate earns.

**13. What is a limitation of this data?**
Only day 1 and day 7 flags, no timestamps, no revenue, one game and one period.
