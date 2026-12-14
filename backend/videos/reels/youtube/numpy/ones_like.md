# NumPy: ones_like

## Title (pick one; first = recommended)

1. np.ones_like in 60 seconds: same shape, same dtype #Shorts  (recommended)
2. np.ones_like vs x / x: the NaN trap #Shorts
3. numpy.ones_like visualized: values ignored, shape copied #Shorts

## Description

```
How np.ones_like works: it reads only x's shape and dtype, ignores its values, and returns a fresh array of ones. A (2, 3) array gives (2, 3) ones, an int64 input gives int64 ones, and unlike x / x it never produces NaN where x is 0.

Quiz: x = np.arange(4) (int64). What does print(np.ones_like(x)) show?
A) [1. 1. 1. 1.]  B) [1 1 1 1]  C) [0 1 2 3]
(answer in the video)

Gotcha: x / x is not ones. x / x → nan where x is 0; np.ones_like(x) → always exactly 1.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/ones_like?tab=animate

np.ones_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.ones_like, numpy ones_like, np.ones, dtype, int64, nan, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(4) (int64). What does print(np.ones_like(x)) show? A) [1. 1. 1. 1.]  B) [1 1 1 1]  C) [0 1 2 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/ones_like.jpg
- Video: frontend/public/reels/numpy/ones_like.mp4
