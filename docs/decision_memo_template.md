# Decision memo template for any A/B test

Use this structure for your next experiment. The generated memo in `outputs/readout.md` follows it.

## 1. Recommendation (one sentence)

Ship, do not ship, or hold, with the single most important number. A busy reader should be able to stop here.

## 2. Results table

One row per metric: control, treatment, difference with confidence interval, p-value, and whether the metric was primary, secondary or a guardrail.

## 3. Is the test trustworthy?

- Sample ratio check
- Rows dropped in cleaning, and why
- Outliers and how they were handled
- Anything odd in the logs

## 4. Could the test have found a small effect?

Minimum detectable effect at 80% power. If the result is "no difference", this is what tells the reader how small a difference was ruled out.

## 5. What this cannot tell us

Name the missing data (revenue, long-term retention) and the missing context (other regions, other seasons).

## 6. Next step

The one follow-up experiment or data request that would most change the decision.

## Writing rules

- Lead with the decision, not the method.
- Report the difference and its interval, not only the p-value.
- Say "no evidence of a difference" only together with how small a difference the test could detect.
- Keep it to one page.
