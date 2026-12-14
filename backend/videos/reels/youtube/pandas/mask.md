# pandas: mask

## Title (pick one; first = recommended)

1. pandas mask in 60 seconds: hide what's True #Shorts  (recommended)
2. pandas df.mask visualized: is 80 greater than 80? #Shorts
3. pandas mask turns ints into floats #Shorts

## Description

```
How DataFrame.mask works: each cell is tested by the condition; cells where it is True become NaN and the rest are copied unchanged. The shape never changes. The NaN makes integer columns float; pass a replacement value to keep integers.

Quiz: Ben's chem score is 80. What is df.mask(df › 80).loc['Ben', 'chem']?
A) NaN  B) 0.0  C) 80.0  D) True
(answer in the video)

Gotcha: NaN turns ints into floats. df.mask(df › 80) → float64: 72 shows as 72.0; df.mask(df › 80, 0) → int64: hidden scores become 0.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/mask?tab=animate

df.mask(df › 80)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas mask, pandas where, conditional replace, NaN, boolean mask, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ben's chem score is 80. What is df.mask(df › 80).loc['Ben', 'chem']? A) NaN  B) 0.0  C) 80.0  D) True Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/mask.jpg
- Video: frontend/public/reels/pandas/mask.mp4
