# NumPy: nonzero

## Title (pick one; first = recommended)

1. np.nonzero in 60 seconds: where are the non-zero values? #Shorts  (recommended)
2. numpy.nonzero visualized: one index array per axis #Shorts
3. np.nonzero always returns a tuple, even in 1-D #Shorts

## Description

```
How np.nonzero works: it returns where the non-zero values are, as a tuple with one index array per axis. For [[0, 3, 0], [5, 0, 7]] you get rows [0, 1, 1] and columns [1, 0, 2], each of shape (3,), read in pairs.

Quiz: What is np.nonzero(x) for x = [[0, 3, 0], [5, 0, 7]]?
A) [3, 5, 7]  B) ([0, 1, 1], [1, 0, 2])  C) [[0, 1], [1, 0], [1, 2]]
(answer in the video)

Gotcha: Always a tuple, even in 1-D. np.nonzero(a) → (array([1, 3, 4]),); np.nonzero(a)[0] → array([1, 3, 4]).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/nonzero?tab=animate

np.nonzero(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.nonzero, numpy nonzero, numpy.nonzero, indices, boolean mask, argwhere, fancy indexing, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.nonzero(x) for x = [[0, 3, 0], [5, 0, 7]]? A) [3, 5, 7]  B) ([0, 1, 1], [1, 0, 2])  C) [[0, 1], [1, 0], [1, 2]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/nonzero.jpg
- Video: frontend/public/reels/numpy/nonzero.mp4
