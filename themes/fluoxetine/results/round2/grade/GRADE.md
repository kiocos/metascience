# How to rate certainty (GRADE), one outcome at a time

You rate from the packet, and may look at `../papers2.csv` (ratings and reasons per paper), `../outside/mcid.md` (how large a difference must be to matter), `../outside/registry_v_paper.csv` and `../outside/registry_silent.csv` (registered trials). Do not look for or open another rater's file in this folder. Do not use what you remember about fluoxetine.

Rate two claims for each outcome:
1. **any**: the true average effect lies on the side the estimate points to (or, when the estimate is about nil, that there is no important effect).
2. **matters**: the true average effect is large enough to matter to patients, by the bar in mcid.md for that condition. If no bar is given, use 0.4 SD or 10 more people in 100, and for harms 1 in 100 for a serious harm and 5 in 100 for a mild one; say so.

Start at high for randomised trials, at low for observational evidence. Take down 0, 1 or 2 levels for each reason, and write the reason in a few words:
- **risk_of_bias**: -1 if most weight comes from trials at high risk or the result changes without them; `some` everywhere is usually 0 or -1 (old trials that do not describe concealment, blinding never tested, subjective outcome); -2 only if nearly all weight is high risk and the direction is in doubt.
- **inconsistency**: trials disagree beyond chance (I2, prediction interval, direction). With 2 or 3 trials the prediction interval says little; look at the trials.
- **indirectness**: other people, dose, comparator, outcome or time than the question. Withdrawal designs, indirect comparisons.
- **imprecision**: rate against the claim. For `any`: does the 95% interval cross no effect? For `matters`: does it cross the bar? Fewer than about 300 to 400 people or 100 events is -1 even if significant. Very few people and a wide interval: -2.
- **publication_bias**: known trials without results, unpublished trials that point the other way, only small positive trials.
- **up**: only observational evidence: large effect, dose response, or bias that would work against the effect.

For 2 or 3 trials the plain interval is in the estimate column and the Hartung-Knapp one beside it; treat the plain one as too narrow.
Certainty: high, moderate, low, very low. Never count the same doubt twice. Do not aim at a particular answer: be as ready to call a null result certain as a positive one.

`verdict`, by what the evidence shows about fluoxetine: `works` / `probably works` / `may work` / `unclear` / `probably little or no benefit` / `no benefit`; for harms and comparisons: `more` / `probably more` / `may be more` / `unclear` / `probably no important difference` / `no important difference` / `less` / `probably less`, about fluoxetine against the comparator.
`plain`: one sentence a non-specialist understands, with the numbers per 100 people if they can be had from the packet.

Output: JSON list, one object per outcome: {"id": "A01", "any": {"start": "high", "risk_of_bias": -1, "inconsistency": 0, "indirectness": 0, "imprecision": 0, "publication_bias": 0, "up": 0, "certainty": "moderate"}, "matters": {same keys, "yes_no": "yes" | "no" | "cannot tell"}, "why": {"risk_of_bias": "...", ...}, "bar": "...", "verdict": "...", "plain": "...", "doubt": "anything in the packet that looks wrong or that a reader must know"}
The certainty must equal start plus the steps (never below very low). Check this with a script before you finish.
