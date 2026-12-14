# pandas: join

## Title (pick one; first = recommended)

1. pandas join in 60 seconds: how many rows? #Shorts  (recommended)
2. pandas join visualized: left join on the index #Shorts
3. pandas join: columns overlap error explained #Shorts

## Description

```
How df.join works: rows are matched on the index, and a left join keeps every left row; unmatched ones get NaN, and right rows with no partner are dropped. Shared column names raise a ValueError unless you pass suffixes.

Quiz: people has ids 1–4, contacts has 2, 3, 5. How many rows does people.join(contacts, how='left') have?
A) 2  B) 5  C) 4  D) 3
(answer in the video)

Gotcha: Overlapping names raise. people.join(people) → ValueError: columns overlap; suffixes=('', '_r') → name_r, city_r, age_r.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/join?tab=animate

people.join(contacts, how='left')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas join, left join, join on index, merge, suffixes, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people has ids 1–4, contacts has 2, 3, 5. How many rows does people.join(contacts, how='left') have? A) 2  B) 5  C) 4  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/join.jpg
- Video: frontend/public/reels/pandas/join.mp4
