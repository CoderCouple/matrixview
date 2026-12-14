# pandas: str_upper

## Title (pick one; first = recommended)

1. pandas str.upper in 60 seconds: the .str accessor #Shorts  (recommended)
2. pandas string methods visualized: str.upper #Shorts
3. Why s.upper() fails in pandas #Shorts

## Description

```
How Series.str.upper works: the .str accessor runs a string method on every cell, so Ana, Ben, Chen, Dev become ANA, BEN, CHEN, DEV with the same index. A Series has no .upper() of its own. In a mixed column, non-strings become NaN; cast with astype(str) first to keep them.

Quiz: s is Ana, Ben, Chen, Dev. Which call returns ANA, BEN, CHEN, DEV?
A) s.upper()  B) s.capitalize()  C) s.str.upper()  D) s.str().upper()
(answer in the video)

Gotcha: Non-strings become NaN. pd.Series(['ana', 5]).str.upper() → 'ANA', NaN: the 5 is lost; .astype(str).str.upper() → 'ANA', '5'.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/str_upper?tab=animate

s.str.upper()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas str, str.upper, string methods, str accessor, text data, data cleaning, pandas Series, pandas tutorial, pandas, DataFrame, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: s is Ana, Ben, Chen, Dev. Which call returns ANA, BEN, CHEN, DEV? A) s.upper()  B) s.capitalize()  C) s.str.upper()  D) s.str().upper() Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/str_upper.jpg
- Video: frontend/public/reels/pandas/str_upper.mp4
