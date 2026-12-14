# NumPy: unique

## Title (pick one; first = recommended)

1. np.unique in 60 seconds: drop duplicates, then sort #Shorts  (recommended)
2. numpy unique visualized: why the result is always 1-D #Shorts
3. np.unique is sorted, not first-appearance order! #Shorts

## Description

```
How np.unique works: it pools every element, drops the duplicates and sorts what is left, so [3, 1, 3, 2, 1] gives [1, 2, 3] with shape (3,). The result is always 1-D, even for a 2-D input, unless you pass axis=0 to get the distinct rows.

Quiz: What is np.unique(np.array([3, 1, 3, 2, 1]))?
A) [3, 1, 2]  B) [1, 2, 3]  C) [1, 1, 2, 3, 3]  D) [2, 1, 2]
(answer in the video)

Gotcha: Unique rows? Pass axis=0. np.unique(pts) → flattened: loose numbers, 1-D; np.unique(pts, axis=0) → distinct rows, shape (M, 2).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/unique?tab=animate

np.unique(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.unique, numpy unique, distinct values, remove duplicates, sorting, axis=0, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.unique(np.array([3, 1, 3, 2, 1]))? A) [3, 1, 2]  B) [1, 2, 3]  C) [1, 1, 2, 3, 3]  D) [2, 1, 2] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/unique.jpg
- Video: frontend/public/reels/numpy/unique.mp4
