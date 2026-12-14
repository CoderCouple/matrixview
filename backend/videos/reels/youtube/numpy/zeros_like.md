# NumPy: zeros_like

## Title (pick one; first = recommended)

1. np.zeros_like in 60 seconds: same shape, same dtype #Shorts  (recommended)
2. np.zeros_like vs np.zeros: the dtype trap #Shorts
3. numpy.zeros_like visualized: values ignored, shape copied #Shorts

## Description

```
How np.zeros_like works: it reads only x's shape and dtype, ignores its values, and returns a fresh array of zeros. A (2, 3) array gives (2, 3) zeros, and an int64 input gives int64 zeros, so pass dtype=float if you need floats.

Quiz: x = np.arange(6) (int64). What is the dtype of np.zeros_like(x)?
A) float64  B) int64  C) float32  D) bool
(answer in the video)

Gotcha: Int in, int zeros out. np.zeros_like(x) → int64 when x is int64; np.zeros_like(x, dtype=float) → float64 zeros.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/zeros_like?tab=animate

np.zeros_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.zeros_like, numpy zeros_like, np.zeros, dtype, int64, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(6) (int64). What is the dtype of np.zeros_like(x)? A) float64  B) int64  C) float32  D) bool Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/zeros_like.jpg
- Video: frontend/public/reels/numpy/zeros_like.mp4
