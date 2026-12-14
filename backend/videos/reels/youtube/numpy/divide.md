# NumPy: divide

## Title (pick one; first = recommended)

1. np.divide in 60 seconds: broadcasting division, visualized #Shorts  (recommended)
2. (3, 4) / (3, 1) = ? numpy divide explained #Shorts
3. Divide by zero in NumPy? No error, just inf and nan #Shorts

## Description

```
How np.divide works: each cell of x is divided by the matching cell of y, with broadcasting, so a (3, 1) column divides every row by its own number and gives a (3, 4) result. It is always true division returning floats, and dividing by zero gives inf or nan with only a warning.

Quiz: x is (3, 4), y is (3, 1). What shape is np.divide(x, y)?
A) (3, 4)  B) (3, 1)  C) (3, 3)  D) an error
(answer in the video)

Gotcha: Divide by zero? Just a warning. np.array([1., 0.]) / 0 → [inf, nan] + a warning; np.isfinite(out) → check before you trust it.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/divide?tab=animate

np.divide(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.divide, numpy divide, numpy.divide, true division, broadcasting, divide by zero, inf nan, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4), y is (3, 1). What shape is np.divide(x, y)? A) (3, 4)  B) (3, 1)  C) (3, 3)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/divide.jpg
- Video: frontend/public/reels/numpy/divide.mp4
