# pandas: set_index

## Title (pick one; first = recommended)

1. pandas set_index in 60 seconds: a column becomes the labels #Shorts  (recommended)
2. pandas set_index visualized: 4×4 becomes 4×3 #Shorts
3. pandas set_index doesn't change df (assign it back) #Shorts

## Description

```
How df.set_index works: the chosen column becomes the row labels and leaves the columns, so a 4 by 4 frame becomes 4 by 3. It returns a new frame, so assign it back to keep the change.

Quiz: df is (4, 4): id, name, city, age. What is df.set_index('name').shape?
A) (4, 4)  B) (3, 4)  C) (4, 3)  D) (4, 5)
(answer in the video)

Gotcha: It returns a copy. df.set_index('name') → df still has a name column; df = df.set_index('name') → now df is indexed by name.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/set_index?tab=animate

df.set_index('name', drop=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas set_index, pandas index, row labels, reset_index, DataFrame index, pandas copy, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 4): id, name, city, age. What is df.set_index('name').shape? A) (4, 4)  B) (3, 4)  C) (4, 3)  D) (4, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/set_index.jpg
- Video: frontend/public/reels/pandas/set_index.mp4
