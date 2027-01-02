---
name: size
description: "Calculate position size only, using the 1% risk rule"
---

Use the `nexustrade` skill to calculate position size ONLY (skip the full 7-step analysis) for:

the text the user gave after the command

Apply the 1% risk rule: `Risk Amount = Portfolio × 0.01`, `Risk Per Share = |Entry − Stop|`, `Shares = Risk Amount ÷ Risk Per Share`, `Position Value = Shares × Entry`. If a portfolio size isn't given, output the table for all three standard sizes ($5,000 / $10,000 / $25,000). Use `calc.py size` from the `nexustrade` skill.
