# NumPy: argmin

## Title (pick one; first = recommended)

1. np.argmin in 60 seconds: the position of the smallest value #Shorts  (recommended)
2. numpy.argmin visualized: positions, not values #Shorts
3. np.argmin with no axis returns a flat index! #Shorts

## Description

```
How np.argmin works: along axis=1 each row gives the column of its smallest value, so a (2, 4) array becomes (2,) int64 positions. Without an axis it returns one index into the flattened array, which np.unravel_index turns back into (row, col); ties go to the first occurrence.

Quiz: What does np.argmin([4., 1., 7., 1.]) return?
A) 1.0  B) 1  C) 3  D) [1, 3]
(answer in the video)

Gotcha: No axis? One flat index. np.argmin(x) → 7: an index into the flat array; np.argmin(x, axis=1) → [1, 3]: one per row.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/argmin?tab=animate

np.argmin(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argmin, numpy argmin, numpy.argmin, argmin vs min, unravel_index, reduction, indices, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.argmin([4., 1., 7., 1.]) return? A) 1.0  B) 1  C) 3  D) [1, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argmin.jpg
- Video: frontend/public/reels/numpy/argmin.mp4
