# Crop guidance: agriculture expert review

The AquaViz farmer dashboard suggests crops using only two things: the depth of
groundwater and the month. Please check the rules below, tick what is correct,
and record every change in the table at the end.

Rules version under review: `crop-guidance-rules-1.0.0`

## 1. Depth of groundwater

Depth is in metres below ground.

| OK | Level of water | Depth (m) | What the farmer reads |
|----|----------------|-----------|-----------------------|
| [ ] | High | 0 to under 5 | Water is close to the surface and easy to pump. |
| [ ] | Moderate | 5 to under 10 | Water is reasonably accessible; use it with care. |
| [ ] | Limited | 10 to under 20 | Water is fairly deep; avoid wasteful irrigation. |
| [ ] | Low | 20 to under 40 | Water is deep and costly to pump. |
| [ ] | Very low | 40 or more | Water is very deep and scarce. |

- [ ] These limits suit the districts where the dashboard is used.
- [ ] The season changes the level by one step: better in Kharif, unchanged in Rabi, worse in Zaid.
- [ ] Which crops are suggested at each level (after the season step) is right:
      High: all crops. Moderate and Limited: medium and low water crops.
      Low and Very low: low water crops only.
- [ ] In July, rice is suggested when water is up to 10 m deep. Is that right?
- [ ] Depths over 200 m are refused as a data error.

## 2. Water need of each crop

High, Medium and Low are our own ratings. The water figures are mm over the
whole growing period, from FAO Irrigation Water Management Training Manual
No. 3, Table 5. The ratings do not follow those figures strictly (for example
onion is High at 350-550 mm, jowar is Low at 450-650 mm), so please check each.

Crops with **no FAO figure**, which need your judgement most: Ragi, Tur,
Chickpea, Mustard, Lentil, Cucumber.

Figures borrowed from a related crop (proxies):

- Moong and Urad use the FAO "bean" row.
- Fodder sorghum uses the FAO "sorghum/millet" row.

### Kharif

| OK | Crop | Water need | FAO figure (mm) | Reason shown to the farmer |
|----|------|------------|-----------------|----------------------------|
| [ ] | Rice | High | 450-700 | Standing water adds flooding losses on top of the FAO range. |
| [ ] | Sugarcane | High | 1500-2500 | Long duration and very high total water use. |
| [ ] | Cotton | High | 700-1300 | Long season with high water use. |
| [ ] | Maize | Medium | 500-800 | Moderate water use; sensitive to stress at flowering. |
| [ ] | Soybean | Medium | 450-700 | Moderate water use, well suited to monsoon rain. |
| [ ] | Groundnut | Medium | 500-700 | Moderate water use; needs moisture at pegging and pod filling. |
| [ ] | Jowar | Low | 450-650 | Hardy, drought-tolerant cereal. |
| [ ] | Bajra | Low | 450-650 | Very drought-tolerant millet. |
| [ ] | Ragi | Low | **none** | Hardy millet often grown rainfed. |
| [ ] | Moong | Low | 300-500 | Short-duration pulse. |
| [ ] | Urad | Low | 300-500 | Short-duration pulse. |
| [ ] | Tur | Low | **none** | Deep-rooted pulse that tolerates dry spells. |

### Rabi

| OK | Crop | Water need | FAO figure (mm) | Reason shown to the farmer |
|----|------|------------|-----------------|----------------------------|
| [ ] | Potato | High | 500-700 | Needs frequent irrigation. |
| [ ] | Onion | High | 350-550 | Shallow roots need frequent irrigation. |
| [ ] | Wheat | Medium | 450-650 | Needs several irrigations at key growth stages. |
| [ ] | Sunflower | Medium | 600-1000 | Moderate irrigation need; deep roots. |
| [ ] | Chickpea | Low | **none** | Grows largely on stored soil moisture. |
| [ ] | Mustard | Low | **none** | Needs few irrigations. |
| [ ] | Lentil | Low | **none** | Needs little irrigation. |
| [ ] | Barley | Low | 450-650 | Tolerates dry conditions better than wheat. |
| [ ] | Pea | Low | 350-500 | Short crop with modest water use. |

### Zaid

| OK | Crop | Water need | FAO figure (mm) | Reason shown to the farmer |
|----|------|------------|-----------------|----------------------------|
| [ ] | Summer paddy | High | 450-700 | Standing water in summer heat means large losses. |
| [ ] | Watermelon | Medium | 400-600 | Moderate water use in summer. |
| [ ] | Muskmelon | Medium | 400-600 | Moderate water use in summer. |
| [ ] | Cucumber | Medium | **none** | Needs regular, light irrigation. |
| [ ] | Tomato | Medium | 400-800 | Needs regular irrigation. |
| [ ] | Moong | Low | 300-500 | Short-duration summer pulse. |
| [ ] | Fodder sorghum | Low | 450-650 | Hardy fodder crop that tolerates heat. |

## 3. Missing regional crops

- [ ] List crops that farmers in the region grow but are not above, with season and water need.
- [ ] List crops above that should be removed for this region.

## 4. Season boundaries

- [ ] Kharif is June to October.
- [ ] Rabi is November to February.
- [ ] Zaid is March to May.
- [ ] A "sowing begins" note for the next season appears in October (Rabi), February (Zaid) and May (Kharif).

## 5. Farmer-friendly wording

- [ ] The depth descriptions in section 1 and the reasons in section 2 are clear to a farmer.
- [ ] "Easily met" and "workable with careful irrigation" (medium water crops) are clear.
- [ ] Season notes are clear:
  - Kharif: Monsoon season; rain supports crops and recharges groundwater.
  - Rabi: Cool, dry winter season; crops rely on stored moisture and irrigation.
  - Zaid: Hot, dry summer season; water demand is high and recharge is low.
- [ ] Advice messages are correct and clear:
  - Water is deep: use drip or sprinkler irrigation, or consider rain-fed crops.
  - Irrigate early in the morning or in the evening, and mulch to reduce evaporation.
  - Avoid drilling new deep borewells.
- [ ] The disclaimer is enough: "General guidance from groundwater depth and season only. Check local soil, rainfall, market prices and advice from the agriculture department or Krishi Vigyan Kendra before sowing."

## 6. Tamil and Hindi translation

The dashboard text is in English only. Translation also needs a software change.

- [ ] Tamil names for all crops and seasons checked.
- [ ] Hindi names for all crops and seasons checked.
- [ ] Depth descriptions, reasons, advice and disclaimer translated into Tamil.
- [ ] The same translated into Hindi.
- [ ] A farmer or field officer has read each translation and understood it.

## Record of changes

| Date | Reviewer | Section / item | Current | Change to | Why |
|------|----------|----------------|---------|-----------|-----|
|      |          |                |         |           |     |
|      |          |                |         |           |     |
|      |          |                |         |           |     |
|      |          |                |         |           |     |
|      |          |                |         |           |     |

New RULES_VERSION (change it whenever any rule changes): ______________________

Reviewed by (name, role): ______________________  Date: ______________
