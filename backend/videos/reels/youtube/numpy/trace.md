# NumPy: trace

## Title (pick one; first = recommended)

1. np.trace in 60 seconds: sum the diagonal #Shorts  (recommended)
2. numpy.trace visualized: 0 + 4 + 8 = 12 #Shorts
3. np.trace on a batch of matrices: the axis trap #Shorts

## Description

```
How np.trace works: it walks the main diagonal from the top-left corner and adds up what it lands on, so a 3 by 3 arange gives 0 + 4 + 8 = 12. Both axes are summed away and the result is a scalar of shape (). For a batch of matrices, pass axis1=1, axis2=2, since the default traces axes 0 and 1.

Quiz: What is the shape of np.trace(x) for a (3, 3) array?
A) (3,)  B) (3, 3)  C) ()  D) (1,)
(answer in the video)

Gotcha: Batches need axis1 and axis2. np.trace(X) → X is (10, 4, 4): gives (4,); np.trace(X, axis1=1, axis2=2) → one trace per matrix, (10,).

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/trace?tab=animate

np.trace(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.trace, numpy trace, matrix trace, diagonal sum, linear algebra, numpy, array shapes, scalar, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the shape of np.trace(x) for a (3, 3) array? A) (3,)  B) (3, 3)  C) ()  D) (1,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/trace.jpg
- Video: frontend/public/reels/numpy/trace.mp4
