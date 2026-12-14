# pandas: assign

## Title (pick one; first = recommended)

1. pandas assign in 60 seconds: add computed columns #Shorts  (recommended)
2. pandas df.assign visualized: where does 8.25 come from? #Shorts
3. pandas assign: why you need a lambda #Shorts

## Description

```
How df.assign works: each keyword adds a column computed from existing ones, and returns a new DataFrame with the rows unchanged. Inside one assign, use a lambda to refer to a column created earlier in the same call.

Quiz: Row 0 has units 3 and price 2.5. With revenue = units * price and with_tax = revenue * 1.1, what is row 0's with_tax?
A) 7.5  B) 8.25  C) 3.3  D) 2.75
(answer in the video)

Gotcha: Use a lambda for new columns. with_tax=df['revenue'] * 1.1 → KeyError: 'revenue'; lambda d: d['revenue'] * 1.1 → sees revenue just made.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/assign?tab=animate

df.assign(revenue=df['units'] * df['price'], with_tax=lambda d: d['revenue'] * (1 + 0.1))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas assign, new column, computed column, lambda, method chaining, feature engineering, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Row 0 has units 3 and price 2.5. With revenue = units * price and with_tax = revenue * 1.1, what is row 0's with_tax? A) 7.5  B) 8.25  C) 3.3  D) 2.75 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/assign.jpg
- Video: frontend/public/reels/pandas/assign.mp4
