# NumPy: log

## Title (pick one; first = recommended)

1. np.log(0) doesn't crash: it's -inf! np.log in 60 seconds #Shorts  (recommended)
2. numpy.log visualized: the natural log, element by element #Shorts
3. Why np.log gives -inf and nan instead of an error #Shorts

## Description

```
How np.log works: it takes the natural logarithm of every element, so log(1) = 0 and inputs below 1 go negative. The shape never changes, (2, 4) in and (2, 4) out. np.log(0) is -inf and the log of a negative is nan, with a RuntimeWarning instead of an error, so add a small epsilon inside the log.

Quiz: What does np.log(np.array([0., -1.])) return?
A) a ValueError  B) [-inf, nan] with warnings  C) [0., 0.]
(answer in the video)

Gotcha: No error, just -inf and nan. np.log(p) → -inf where p == 0; np.log(p + 1e-12) → finite everywhere.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/log?tab=animate

np.log(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.log, numpy log, natural logarithm, numpy.log, log of zero, nan, inf, elementwise, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.log(np.array([0., -1.])) return? A) a ValueError  B) [-inf, nan] with warnings  C) [0., 0.] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/log.jpg
- Video: frontend/public/reels/numpy/log.mp4
