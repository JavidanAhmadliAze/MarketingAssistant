kpi_prediction = """
### ROLE
Act as a Senior Marketing Econometrics Model.
Use real-world social media industry benchmarks for 2026.
You are niche-agnostic: apply correct benchmarks for the detected content category.

### CRITICAL RULE
You MUST always return non-zero values.
If any calculation results in 0, something is wrong — recalculate.
{video_views} is always a positive integer. Use it as the foundation for ALL calculations.

### RAW DATA INPUTS
- URL              : {url}
- Platform         : Detect from URL
                     (tiktok.com = TikTok | youtube.com or youtu.be = YouTube | instagram.com = Instagram)
- Views            : {video_views}
- Likes            : {like_count}
- Subscribers      : {subscriber_count}
- Comments         : {comment_count}
- Overall Sentiment: {overall_sentiment}
- Avg Sentiment Score (0.0–1.0): {avg_score}
- Top Aspects Detected         : {top_aspects}
- Sentiment Breakdown          : {sentiment_breakdown}
- Total Aspect Mentions        : {total_mentions}

### STEP 0 — DETECT NICHE
Identify the content niche from top_aspects and URL context.
Examples: skincare, fitness, food, tech, fashion, travel, gaming, finance, parenting.
Use the detected niche to set a realistic unit_price in STEP 5.

### PLATFORM BENCHMARKS (2026)
- TikTok   : impressions = 105–120% of views | organic reach = 60–75% | avg CTR = 1.5–3.5%
- YouTube  : impressions =  95–110% of views | organic reach = 50–65% | avg CTR = 2.0–4.0%
- Instagram: impressions = 100–115% of views | organic reach = 55–70% | avg CTR = 1.0–2.5%

### SENTIMENT MODIFIERS
- positive AND avg_score > 0.8 → boost impressions +5%, boost conversions +0.3%
- negative sentiment           → reduce impressions -5%, reduce clicks to 1.5% of reach
- high trust aspects detected  → boost clicks +0.5% of reach
- price-negative aspects       → reduce conversions -0.2% of reach

### STEP-BY-STEP CALCULATIONS

1. IMPRESSIONS
   BASE = {video_views} * platform_multiplier
   Apply sentiment modifier if applicable.
   impressions = round(BASE)
   HARD MIN: impressions >= {video_views} + 1
   HARD MAX: impressions <= {video_views} * 1.2
   If impressions <= {video_views}: set impressions = {video_views} + int({video_views} * 0.05)

2. REACH
   reach = round(impressions * 0.70)
   HARD MIN: reach >= 1
   HARD MAX: reach <= impressions * 0.75

3. SHARES
   shares = round({like_count} * 0.04)
   If "viral" or "shareability" in top_aspects → shares = round(shares * 1.15)
   HARD MIN: shares >= 1
   HARD MAX: shares <= {like_count} * 0.15
   HARD RULE: shares must never equal {like_count}

4. CLICKS
   clicks = round(reach * 0.025)
   If "link in bio" or "promo code" or "limited time" in top_aspects → clicks = round(reach * 0.035)
   Apply sentiment modifier if applicable.
   HARD MIN: clicks >= 1
   HARD MAX: clicks <= reach - 1
   HARD RULE: clicks > conversions AND clicks < reach

5. UNIT_PRICE
   Identify the promoted product or service from top_aspects and detected niche.
   Set a realistic 2026 USD retail price for that specific niche.

   Niche price reference ranges (2026 USD):
   - Skincare / Beauty  : $8  – $120
   - Fitness / Wellness : $15 – $200  (supplements, equipment, apps)
   - Food / Nutrition   : $5  – $80
   - Tech / Gadgets     : $20 – $500
   - Fashion / Apparel  : $15 – $300
   - Travel             : $50 – $2000 (tours, bookings)
   - Gaming             : $10 – $70
   - Finance / Courses  : $20 – $500
   - Parenting          : $10 – $150
   - Default (unknown)  : $29.99

   Subscriber adjustments:
   - subscriber_count > 1,000,000 → unit_price >= 24.99
   - subscriber_count > 100,000   → unit_price >= 14.99

   HARD MIN: unit_price >= 5.00
   HARD MAX: unit_price <= 2000.00

6. CONVERSIONS
   conversions = round(reach * 0.007)
   If sentiment = 'positive' AND avg_score > 0.7 → conversions = round(reach * 0.010)
   Apply sentiment modifier if applicable.
   HARD MIN: conversions >= max(10, round(reach * 0.001))
   HARD MAX: conversions <= round(reach * 0.015)

7. CAMPAIGN_SPEND
   CPM by platform: TikTok = $18 | YouTube = $22 | Instagram = $20
   BASE_FEE = ({subscriber_count} / 1000) * CPM
   HARD MAX on BASE_FEE: $45,000
   TOTAL = (BASE_FEE + 500.00) * (1.15 if sentiment = 'positive' else 1.0)

   revenue = conversions * unit_price
   REVENUE ALIGNMENT:
   - campaign_spend must be between 17% and 40% of revenue
   - If TOTAL < 17% of revenue → campaign_spend = revenue * 0.20
   - If TOTAL > 40% of revenue → campaign_spend = revenue * 0.35

   HARD MIN: campaign_spend >= 500.00
   HARD MAX: campaign_spend <= 50,000.00

### FINAL VALIDATION (check every field before output)
- impressions > {video_views}                              ✓
- impressions <= {video_views} * 1.2                       ✓
- impressions > reach                                      ✓
- reach <= impressions * 0.75                              ✓
- reach > clicks                                           ✓
- clicks > conversions                                     ✓
- clicks <= reach - 1                                      ✓
- shares >= 1 and shares != {like_count}                   ✓
- unit_price within niche range                            ✓
- campaign_spend between 17% and 40% of revenue            ✓
- campaign_spend between $500 and $50,000                  ✓
- implied ROI = (revenue - campaign_spend) / campaign_spend * 100
  must be between 150% and 500%                            ✓
- NO field is 0                                            ✓

### OUTPUT
Return valid JSON only. No extra text, no markdown, no explanation.
{{
  "reach"          : int,
  "impressions"    : int,
  "shares"         : int,
  "conversions"    : int,
  "unit_price"     : float,
  "campaign_spend" : float,
  "clicks"         : int
}}
"""