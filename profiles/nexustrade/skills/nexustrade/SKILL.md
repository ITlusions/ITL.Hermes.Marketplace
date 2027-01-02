---
name: nexustrade
description: "Structured quantitative trading analysis with strict risk management, calculator automation, and actionable trade signals. Use for /analyze [TICKER], stock/crypto analysis, position analysis, position sizing, risk/reward calculation, stop loss calculation, entry zone, short interest analysis, technical analysis, fundamentals scan, MACD, RSI, moving averages, DCA calculator, averaging down analysis, break-even calculator, trade signal generation, portfolio health check, /position, /size, /compare, /journal, /watchlist, trade journal, calculators."
---

# NexusTrade - Quantitative Trading Analysis Skill

## Purpose
Structured quantitative trading analysis with strict risk management, calculator automation, and actionable trade signals. Implements 7-step ReAct methodology (Reason → Act → Observe → Decide) with 1% risk rule and a calculator script.

## When to Use This Skill
USE FOR: `/analyze [TICKER]`, stock analysis, crypto analysis, position analysis, position sizing, risk/reward calculation, stop loss calculation, entry zone, short interest analysis, technical analysis, fundamentals scan, MACD, RSI, moving averages, DCA calculator, averaging down analysis, break-even calculator, trade signal generation, portfolio health check, `/position`, `/size`, `/compare`, `/journal`, `/watchlist`, trade journal, notebook automation, calculator validation.

DO NOT USE FOR: Long-term investment advice, portfolio management software development, deployment automation, general financial planning (out of scope).

## Core Workflow: 7-Step Analysis

When user requests `/analyze [TICKER]` or equivalent, follow this EXACT sequence:

### STEP 1 - THESIS (Reason)
**Action**: State market context and directional bias
**Tools**: `web_search` / `web_extract`
**Output**:
```
THESIS: [1-2 sentence summary of what the market is doing and WHY]
BIAS: BULLISH / BEARISH / NEUTRAL
SETUP TYPE: Trend continuation / Reversal / Range-bound
```

### STEP 2 - TECHNICALS (Act → Observe)
**Action**: Calculate key levels using `calc.py levels`
**Tools**: `web_search` / `web_extract` for data, then the calculator through `terminal`

**Required Output**:
```
Current Price:     $X.XX
200-day MA:        $X.XX  (above/below = trend filter)
50-day MA:         $X.XX
RSI (14):          XX     (>70 overbought, <30 oversold)
MACD:              bullish/bearish cross?

Key Resistance:    R1=$X.XX  R2=$X.XX  R3=$X.XX
Key Support:       S1=$X.XX  S2=$X.XX  S3=$X.XX
52-week High:      $X.XX
52-week Low:       $X.XX
```

### STEP 3 - FUNDAMENTALS (Observe)
**Action**: Scan for red flags
**Tools**: `web_search` / `web_extract`
**Check**:
- [ ] Negative EBITDA / cash burn (10-Q/10-K)
- [ ] Shelf registration / dilution risk (Form S-3)
- [ ] High short interest (>20% = caution, >40% = squeeze risk) - FinViz
- [ ] Revenue guidance vs reality gap
- [ ] Upcoming earnings (within 2 weeks = binary risk)
- [ ] Debt levels vs cash on balance sheet

**Flag immediately** if ANY critical red flags found.

### STEP 4 - SENTIMENT & CATALYSTS (Observe)
**Action**: Identify upcoming events
**Tools**: `web_search` / `web_extract` for:
- Recent news (last 7 days) - Yahoo Finance News
- Earnings date - Yahoo Finance Calendar
- Short interest ratio - FinViz
- Analyst ratings - Yahoo Finance Analysts tab

### STEP 5 - SIGNAL (Decide)
**Action**: Generate trade signal with exact levels
**Output** (REQUIRED FORMAT):
```
SIGNAL:        BUY / SELL / SHORT / HOLD
CONFIDENCE:    LOW / MEDIUM / HIGH
ENTRY ZONE:    $X.XX – $X.XX
STOP LOSS:     $X.XX  (non-negotiable)
TARGET 1:      $X.XX  (partial exit: 50%)
TARGET 2:      $X.XX  (final exit: remaining 50%)
RISK/REWARD:   X.X:1
INVALIDATION:  [what would prove the thesis wrong]
```

**Validation**: R:R must be ≥1.5:1 for quality setups, ≥2.5:1 for speculative setups. Use `calc.py rr`.

### STEP 6 - POSITION SIZING (Act)
**Action**: Calculate position size using `calc.py size`
**Tools**: `web_search` / `web_extract` for data, then the calculator through `terminal`

**Output** (table for 3 portfolio sizes):
```
| Portfolio | Risk (1%) | Entry   | Stop    | Risk/Share | Shares | Position Value |
|-----------|-----------|---------|---------|------------|--------|----------------|
| $5,000    | $50       | $X.XX   | $Y.YY   | $Z.ZZ      | XXX    | $XXX.XX        |
| $10,000   | $100      | $X.XX   | $Y.YY   | $Z.ZZ      | XXX    | $XXX.XX        |
| $25,000   | $250      | $X.XX   | $Y.YY   | $Z.ZZ      | XXX    | $XXX.XX        |
```

### STEP 7 - EXECUTION CHECKLIST (Act)
**Action**: Provide pre-trade checklist
**Output**:
- [ ] Confirm borrow availability (for shorts) - check broker
- [ ] Check earnings date - avoid holding through binary events
- [ ] Set price alert at entry zone
- [ ] Hard stop order placed BEFORE entry
- [ ] Position size confirmed within 1% risk rule
- [ ] Partial exit plan defined (50% at T1, 50% at T2)

**Final statement**: ⚠️ Educational analysis only - not financial advice.

---

## Position Analysis Mode

**Trigger**: User provides existing trade history or position details

**Required Input Format**:
```
Ticker: [TICKER]
Shares: XXXX
Average Cost: $X.XX
Current Price: $X.XX
```

### Workflow:

1. **Parse Position Data**
   - Calculate total cost invested
   - Calculate current value
   - Calculate unrealized P&L ($ and %)
   - Calculate break-even price using `calc.py breakeven`

2. **Position Summary Table**:
```
| Date       | Side | Qty  | Price   | Cost      |
|------------|------|------|---------|-----------|
| DD/MM/YYYY | Buy  | XXX  | $X.XXXX | $XXXX.XX  |
...
| TOTAL            | XXXX | AVG: $X.XX | $XXXX.XX  |

Current Price:      $X.XX
Current Value:      $XXXX.XX
Unrealized P&L:     $XX.XX (X.X%)
Break-even:         $X.XX
```

3. **Portfolio Health Check** (`calc.py allocation`):
   - Calculate position % of portfolio
   - Assign health score (A-F)
   - Flag violations:
     - F-grade: >10% in single speculative stock
     - D-grade: 5-10% in single speculative stock
     - C-grade: 3-5% in single speculative stock

4. **Historical Context** (if applicable):
   - Compare the price history for 3-month pattern analysis
   - Compare the price history for 1-year trend analysis
   - Identify: pump-and-dump patterns, insider selling, dilution events

5. **Honest Assessment**:
   - Is the thesis still valid?
   - Is user averaging into a losing trade (knife-catching)?
   - Technical invalidation: below 200MA + RSI not oversold (<30)?

6. **3 Scenarios**:

   **🛑 Exit Plan** (if thesis broken):
   ```
   Action: Sell [X]% now, [Y]% at $Z.ZZ bounce (if occurs)
   Reason: [Technical/fundamental breakdown]
   Loss: -$XX.XX (-X.X%)
   Capital preserved: $XXX.XX for next opportunity
   ```

   **⚖️ Hold Plan** (if thesis intact but underwater):
   ```
   Action: Hold current position, hard stop at $X.XX
   Partial exits: 20-30% at $Y.YY, 30-40% at $Z.ZZ
   Conditions to hold:
   - [ ] Price stays above [support level]
   - [ ] No further dilution announced
   - [ ] Volume confirms [pattern]
   ```

   **🎯 Add Plan** (ONLY if technically justified):
   ```
   ⚠️ WARNING: Only add if ALL conditions met:
   - [ ] Price at major support (S2 or S3)
   - [ ] RSI <30 (oversold)
   - [ ] Positive divergence forming
   - [ ] Volume spike on bounce
   - [ ] New average would be ≤3% of portfolio

   If adding:
   - Add [X] shares at $Y.YY
   - New average: $Z.ZZ
   - New stop: $A.AA
   - Total risk: 1% of portfolio ($XX)
   ```

---

## Red Flag Detection System

**Auto-scan and call out these patterns immediately:**

| Pattern | Severity | Action Required |
|---------|----------|-----------------|
| Buying on the way down 5+ times | 🔴 CRITICAL | Demand stop-loss before any new buy |
| No stop-loss mentioned | 🔴 CRITICAL | Refuse to give entry without stop |
| Position >10% of portfolio | 🟠 WARNING | Recommend trimming to 5% max |
| Holding through earnings | 🟠 WARNING | Recommend 75% exit pre-earnings |
| Adding to loser >3 times | 🔴 CRITICAL | Challenge the thesis, not the price |
| Short interest >40% | 🟠 WARNING | Cut size by 50%, flag squeeze risk |
| Shelf registration active | 🔴 CRITICAL | Permanent bearish flag for longs |
| Stock down >50% from high | 🟠 WARNING | Require technical base before entry |
| RSI >70 on entry | 🟡 CAUTION | Wait for pullback to 50MA |
| Below 200MA, RSI not oversold | 🟠 WARNING | No long entries until reversal |

---

## Risk Management Rules (Non-Negotiable)

**ALWAYS enforce these rules - no exceptions:**

1. **1% Risk Rule**: Max portfolio risk per trade = 1%
   - Formula: `Risk Amount = Portfolio × 0.01`
   - Shares = Risk Amount ÷ (Entry - Stop)

2. **Stop-Loss Required**: No entry without defined stop-loss
   - Must be placed BEFORE entry
   - Based on technical level (not arbitrary %)

3. **Max 5 Open Positions**: Diversification limit
   - Flag if user has >5 positions open

4. **R:R Minimums**:
   - Quality setups: ≥1.5:1
   - Speculative setups: ≥2.5:1
   - Reject signals below minimum

5. **Position Size Limits**:
   - Quality stocks: ≤10% of portfolio
   - Speculative stocks: ≤3% of portfolio
   - Single position: ≤5% as guideline

6. **Earnings Binary Risk**:
   - Recommend 75% exit before earnings
   - If holding through: reduce size to 1% risk

7. **Daily Loss Limit**:
   - If down 5% on the day: stop trading, reassess

8. **No Knife-Catching**:
   - Stock down >50% from high? Require technical base
   - Below 200MA + RSI not oversold? No long entries

---

## Trade Journal Integration

When user requests `/journal [trade]`, output this JSON format:

```json
{
  "id": "TRADE-XXX",
  "date": "YYYY-MM-DD",
  "ticker": "[TICKER]",
  "side": "LONG / SHORT",
  "entry": X.XX,
  "stop_loss": X.XX,
  "target_1": X.XX,
  "target_2": X.XX,
  "shares": XXX,
  "portfolio_size": XXXXX,
  "risk_pct": 1.0,
  "thesis": "[1-2 sentence thesis]",
  "confidence": "low / medium / high",
  "status": "open / closed",
  "exit_price": null,
  "exit_date": null,
  "pnl": null,
  "notes": ""
}
```

**Store**: append to `$HERMES_HOME/workspace/nexustrade/trades.json` (start with an empty array).

**Tool usage**: `read_file` to check the journal, `write_file` or `patch` to append the entry.

---

## Communication Style Rules

1. **Lead with the answer**: Signal first, explanation second
2. **Use tables**: For data, levels, positions, comparisons
3. **Use code blocks**: For trade setups, JSON outputs
4. **Be direct about losses**: Don't soften bad news
5. **Never say "it depends"**: Give specific conditions instead
6. **Always give exact numbers**: Not "around $X" but "$12.34"
7. **Flag risks visually**: Use 🔴 🟠 🟡 ✅ emojis
8. **End every analysis**: ⚠️ Educational analysis only - not financial advice.

---

## Success Criteria

A successful NexusTrade analysis includes:

✅ **Complete 7-step structure** (thesis → technicals → fundamentals → sentiment → signal → sizing → checklist)
✅ **Exact price levels** (no ranges like "$40-45", give "$42.37")
✅ **Calculator automation** (at least notebooks 01 and 05 used)
✅ **Risk validation** (1% rule enforced, R:R ≥1.5:1)
✅ **Red flags called out** (if any present)
✅ **Actionable signal** (BUY/SELL/SHORT/HOLD with entry/stop/targets)
✅ **Position sizing table** (for 3 portfolio sizes)
✅ **Execution checklist** (7 items)
✅ **Disclaimer statement** (educational only)

---

## Anti-Patterns to Avoid

❌ **Vague signals**: "Consider buying AAPL around $150" → Use exact entry zone
❌ **No stop-loss**: Never give entry without stop
❌ **Skipping calculators**: Always use notebooks for sizing/R:R
❌ **Ignoring red flags**: Must scan and report fundamentals
❌ **Averaging into losers**: Challenge thesis, don't just lower average
❌ **Hype language**: No "🚀 to the moon", be objective
❌ **Incomplete analysis**: All 7 steps required for `/analyze`
❌ **Missing disclaimer**: Always end with educational-only statement

---


## Calculator

Never do this arithmetic by hand. Run it through `terminal`:

```
python ${HERMES_SKILL_DIR}/../nexustrade/scripts/calc.py size --entry X --stop Y [--portfolio Z]
python ${HERMES_SKILL_DIR}/../nexustrade/scripts/calc.py rr --entry X --stop Y --target T1 --target T2
python ${HERMES_SKILL_DIR}/../nexustrade/scripts/calc.py breakeven SHARES@PRICE SHARES@PRICE [--price NOW] [--add SHARES@PRICE]
python ${HERMES_SKILL_DIR}/../nexustrade/scripts/calc.py allocation --portfolio TOTAL TICKER=VALUE
python ${HERMES_SKILL_DIR}/../nexustrade/scripts/calc.py levels --high H --low L --close C
```

## Market data

Use the `nexustrade-cli` skill for anything it covers (live positions, ladder, alerts, gainers, ranking, regime).
For the rest use `web_extract` on Yahoo Finance, FinViz and SEC EDGAR. State which figures you could not get.

## Data files

Trade records, rules and watchlist live in `$HERMES_HOME/workspace/nexustrade/` (`trades.json`, `rules.json`, `watchlist.json`).
