# pandas: str_contains

## Title (pick one; first = recommended)

1. pandas str.contains in 60 seconds: it's a regex #Shorts  (recommended)
2. pandas str.contains visualized: a True/False mask #Shorts
3. pandas str.contains: regex=False for literal dots #Shorts

## Description

```
How Series.str.contains works: each string is tested against a pattern and becomes True or False, giving a mask with the same index. The pattern is a regular expression by default, so 'e$' means ends with e and '.' matches anything; pass regex=False to search for the literal text.

Quiz: s is tea, coffee, coffee, tea, tea, cake. How many True values does s.str.contains('e$') give?
A) 6  B) 0  C) 2  D) 3
(answer in the video)

Gotcha: Patterns are regex by default. s.str.contains('.') → True for every row; contains('.', regex=False) → only a real dot matches.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/str_contains?tab=animate

s.str.contains('e$')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas str.contains, regex, string matching, boolean mask, filter rows, text data, pandas Series, data cleaning, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s is tea, coffee, coffee, tea, tea, cake. How many True values does s.str.contains('e$') give? A) 6  B) 0  C) 2  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/str_contains.jpg
- Video: frontend/public/reels/pandas/str_contains.mp4
