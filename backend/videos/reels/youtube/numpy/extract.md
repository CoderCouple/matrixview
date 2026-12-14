# NumPy: extract

## Title (pick one; first = recommended)

1. np.extract in 60 seconds: why a (2, 3) mask gives a 1-D array #Shorts  (recommended)
2. numpy.extract visualized: boolean masks, row by row #Shorts
3. np.extract vs np.where: lose the shape or keep it? #Shorts

## Description

```
How np.extract works: the True cells of a mask let the matching values of x through, read in row-major order into a flat 1-D array, exactly like x[cond]. A (2, 3) mask with 3 Trues gives shape (3,); to keep the (2, 3) shape use np.where(cond, x, 0).

Quiz: x is (2, 3) and cond has 3 Trues. What shape is np.extract(cond, x)?
A) (2, 3)  B) (3,)  C) (1, 3)  D) (3, 1)
(answer in the video)

Gotcha: Need the shape? Use np.where. np.extract(cond, x) → flat, shape (3,); np.where(cond, x, 0) → keeps shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/extract?tab=animate

np.extract(cond, x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.extract, numpy extract, boolean mask, boolean indexing, np.where, row-major order, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3) and cond has 3 Trues. What shape is np.extract(cond, x)? A) (2, 3)  B) (3,)  C) (1, 3)  D) (3, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/extract.jpg
- Video: frontend/public/reels/numpy/extract.mp4
