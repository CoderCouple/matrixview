# NumPy: argwhere

## Title (pick one; first = recommended)

1. np.argwhere in 60 seconds: one row per non-zero #Shorts  (recommended)
2. What shape does np.argwhere return? (hits, axes) #Shorts
3. np.argwhere vs np.nonzero, visualized #Shorts

## Description

```
How np.argwhere works: it walks the array in row-major order and writes down the coordinates of every non-zero entry, one row per hit. The result has shape (number of non-zeros, number of axes), so a (2, 3) array with 3 non-zeros gives (3, 2). To index x, use np.nonzero instead.

Quiz: x is (3, 4) with 5 non-zeros. Shape of np.argwhere(x)?
A) (5,)  B) (2, 5)  C) (5, 2)  D) (3, 4)
(answer in the video)

Gotcha: Don't index x with it. x[np.argwhere(x)] → IndexError: pairs read as rows; x[np.nonzero(x)] → [3, 5, 7].

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/argwhere?tab=animate

np.argwhere(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argwhere, numpy argwhere, np.nonzero, indices, coordinates, boolean mask, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4) with 5 non-zeros. Shape of np.argwhere(x)? A) (5,)  B) (2, 5)  C) (5, 2)  D) (3, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argwhere.jpg
- Video: frontend/public/reels/numpy/argwhere.mp4
