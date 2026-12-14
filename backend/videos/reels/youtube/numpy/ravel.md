# NumPy: ravel

## Title (pick one; first = recommended)

1. np.ravel in 60 seconds: any shape into one flat line #Shorts  (recommended)
2. np.ravel vs flatten: view or copy? #Shorts
3. What shape does np.ravel give for (2, 3, 2)? #Shorts

## Description

```
How np.ravel works: it reads the array row by row, block by block, and lays every element out in one 1-D line, so (2, 3, 2) becomes (12,). It returns a view when it can, so edits can reach the original; x.flatten() always copies.

Quiz: x has shape (2, 3, 2). What is np.ravel(x).shape?
A) (2, 6)  B) (12,)  C) (1, 12)  D) (6, 2)
(answer in the video)

Gotcha: Ravel can be a view. np.ravel(x)[0] = 99 → a view: x changes too; x.flatten()[0] = 99 → a copy: x is safe.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/ravel?tab=animate

np.ravel(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.ravel, numpy ravel, flatten, view vs copy, row-major order, reshape, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (2, 3, 2). What is np.ravel(x).shape? A) (2, 6)  B) (12,)  C) (1, 12)  D) (6, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/ravel.jpg
- Video: frontend/public/reels/numpy/ravel.mp4
