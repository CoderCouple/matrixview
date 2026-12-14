# pandas: concat_rows

## Title (pick one; first = recommended)

1. pandas concat in 60 seconds: stacking rows #Shorts  (recommended)
2. pd.concat visualized: where do the NaNs come from? #Shorts
3. pandas concat: duplicate index labels #Shorts

## Description

```
How pd.concat stacks rows: the tables are placed one under the other and lined up by column name. Columns only one side has are filled with NaN on the other. The old index labels are kept, so pass ignore_index=True to renumber.

Quiz: people is (4, 4), newcomers is (3, 4), with 3 shared columns. What is pd.concat([people, newcomers]).shape?
A) (7, 4)  B) (4, 5)  C) (7, 8)  D) (7, 5)
(answer in the video)

Gotcha: Labels repeat after concat. out.loc[0] → 2 rows: Ana and Gus; ignore_index=True → labels 0 to 6, all unique.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/concat_rows?tab=animate

pd.concat([people, newcomers], ignore_index=False, join='outer')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas concat, pd.concat, append rows, stack DataFrames, ignore_index, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people is (4, 4), newcomers is (3, 4), with 3 shared columns. What is pd.concat([people, newcomers]).shape? A) (7, 4)  B) (4, 5)  C) (7, 8)  D) (7, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/concat_rows.jpg
- Video: frontend/public/reels/pandas/concat_rows.mp4
