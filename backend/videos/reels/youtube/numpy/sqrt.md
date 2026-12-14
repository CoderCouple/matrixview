# NumPy: sqrt

## Title (pick one; first = recommended)

1. np.sqrt in 60 seconds: why sqrt(-4) is nan #Shorts  (recommended)
2. numpy sqrt visualized: elementwise roots, same shape #Shorts
3. np.sqrt vs np.emath.sqrt: negative numbers explained #Shorts

## Description

```
How np.sqrt works: every element goes through the square-root curve on its own, so a (2, 4) array of perfect squares 0 to 49 becomes 0 to 7, still (2, 4) but as float64. A negative input gives nan with a RuntimeWarning instead of an error; np.emath.sqrt(-4) returns the complex root 2j.

Quiz: What does np.sqrt(np.array([-4.])) return?
A) array([-2.])  B) array([2j])  C) array([nan])  D) a ValueError
(answer in the video)

Gotcha: Negative input: nan, not an error. np.sqrt(np.array([-4.])) → array([nan]) + RuntimeWarning; np.emath.sqrt(-4) → 2j, a complex root.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/sqrt?tab=animate

np.sqrt(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sqrt, numpy sqrt, square root, elementwise, nan, np.emath.sqrt, float64, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.sqrt(np.array([-4.])) return? A) array([-2.])  B) array([2j])  C) array([nan])  D) a ValueError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sqrt.jpg
- Video: frontend/public/reels/numpy/sqrt.mp4
