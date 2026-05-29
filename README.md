# Field Notes: Awareness Breakpoint Simulation

## Executive Summary

This simulation models a 90-day marketing campaign across 5,000 users, 3 brands, and 5 channels. 
The core finding: **awareness campaigns break at 29 exposures**, beyond which additional ads 
reduce conversions rather than improve them.

---

## Methodology: AI-Powered Data Simulation

**This analysis uses synthetically generated data created with Claude to model realistic marketing behavior.**

Rather than relying on limited historical data, this simulation:
- Generated 1.1M realistic user-brand-day records
- Modeled memory decay using exponential functions (realistic forgetting curves)
- Simulated fatigue accumulation with channel and user-specific sensitivity
- Created probabilistic outcomes based on memory, fatigue, and user preferences
- No creative rotation (worst-case scenario for ad fatigue)

**Important:** This models a campaign with no creative variation. Real campaigns perform 
better with ad rotation. Findings show the upper bound of fatigue risk.

---

## Key Findings

### Finding 1: The Breakpoint is Real
- **Optimal frequency:** 29 exposures
- **Peak conversion:** 1.03%
- **After 29:** Conversion crashes 100%, averaging only 0.2% at 90 exposures
- **Implication:** Current campaign (74-90 exposures) is 2-3x over-saturated

### Finding 2: Brand Affinity is Protective
- High affinity users tolerate 32 exposures (vs 29 overall)
- High affinity users convert 3.8x better (3.12% vs 0.82%)
- Low affinity users need 52 exposures but convert poorly anyway
- **Implication:** Target high-affinity audiences, not broad reach

### Finding 3: Noise Doesn't Shift the Breakpoint
- Both low-noise and high-noise markets peak at 29 exposures
- High-noise markets convert 3x better at peak (1.72% vs 0.57%)
- **Implication:** High-noise markets reward message clarity

### Finding 4: Channel Selection Matters Dramatically
- **Safest:** ooh (0.8), search (0.9)
- **Dangerous:** display (1.3), social_feed (1.5)
- **Implication:** Replace social_feed with ooh to reduce fatigue while increasing signal strength

---

## Recommendations

1. **Cap frequency at 29 exposures per user per brand**
2. **Prioritize high-affinity audience segments**
3. **Shift budget from social_feed to ooh and search**
4. **In high-noise markets, focus on message clarity over frequency**

---

## Data Summary

- Dataset: 1.1M daily records across 90 days
- Users: 5,000
- Brands: 3
- Channels: 5 (social_feed, ooh, video, search, display)
- Key metric: Fatigue > Memory in 99.7% of cases
