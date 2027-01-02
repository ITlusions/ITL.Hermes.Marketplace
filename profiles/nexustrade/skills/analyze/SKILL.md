---
name: analyze
description: "Run the full NexusTrade 7-step analysis (thesis → technicals → fundamentals → sentiment → signal → sizing → checklist) on a ticker"
---

Use the `nexustrade` skill to run a full 7-step analysis on **the text the user gave after the command**.

Follow the exact sequence: MACRO SNAPSHOT → TECHNICAL STRUCTURE → CATALYST SCAN → FLOAT & SHORT ANALYSIS → TRADE SETUP → RISK ASSESSMENT (1-5 score per factor) → VERDICT & POSITION SIZING (1% risk rule, tables for $5,000/$10,000/$25,000, explicit TRADE/PASS/WATCH decision) → execution checklist. Use exact price levels, not ranges. End with the educational-only disclaimer.
