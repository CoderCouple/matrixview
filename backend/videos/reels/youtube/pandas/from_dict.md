# pandas: from_dict

## Title (pick one; first = recommended)

1. pandas from_dict in 60 seconds: dict to DataFrame #Shorts  (recommended)
2. pd.DataFrame.from_dict visualized #Shorts
3. pandas from_dict: why scalars raise ValueError #Shorts

## Description

```
How pd.DataFrame.from_dict works: each key becomes a column header and each list becomes that column's values, with rows labelled 0, 1, 2. A dict of plain scalars raises a ValueError; wrap the values in lists.

Quiz: Three keys, each a list of 3 values. What is pd.DataFrame.from_dict(d).shape?
A) (3, 1)  B) (3, 3)  C) (1, 3)  D) (9, 1)
(answer in the video)

Gotcha: Scalars need a list (or an index). from_dict(dict(a=1, b=2)) → ValueError: all scalar values; from_dict(dict(a=[1], b=[2])) → works: one row.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/from_dict?tab=animate

pd.DataFrame.from_dict(dict(city=['Paris', 'Tokyo', 'Lima'], units=[3, 5, 7], price=[2.5, 4.0, 6.0]), orient='columns')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas from_dict, dict to DataFrame, create DataFrame, orient, ValueError, pandas basics, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Three keys, each a list of 3 values. What is pd.DataFrame.from_dict(d).shape? A) (3, 1)  B) (3, 3)  C) (1, 3)  D) (9, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/from_dict.jpg
- Video: frontend/public/reels/pandas/from_dict.mp4
