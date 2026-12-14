# pandas: sort_index

## Title (pick one; first = recommended)

1. pandas sort_index in 60 seconds: sort by labels #Shorts  (recommended)
2. pandas sort_index vs sort_values, visualized #Shorts
3. pandas sort_index: why capitals come first #Shorts

## Description

```
How df.sort_index works: rows are reordered by their index labels instead of their values, and each row moves whole. Duplicate labels are allowed and keep their original order with a stable sort. Labels sort as text, so uppercase comes before lowercase; pass a key to sort case-insensitively.

Quiz: df is indexed by product: tea, coffee, coffee, tea, tea, cake. What is the first label after df.sort_index()?
A) cake  B) coffee  C) tea  D) an error
(answer in the video)

Gotcha: Capitals sort first. df.sort_index() → 'Tea' sorts before 'cake'; key=lambda i: i.str.lower() → cake, tea, Tea.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/sort_index?tab=animate

df.sort_index(axis=0, ascending=True, kind='stable')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sort_index, sort by index, sort_values, stable sort, index labels, case insensitive sort, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed by product: tea, coffee, coffee, tea, tea, cake. What is the first label after df.sort_index()? A) cake  B) coffee  C) tea  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sort_index.jpg
- Video: frontend/public/reels/pandas/sort_index.mp4
