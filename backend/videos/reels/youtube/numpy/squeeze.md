# NumPy: squeeze

## Title (pick one; first = recommended)

1. np.squeeze in 60 seconds: (1, 4) to (4,) #Shorts  (recommended)
2. np.squeeze raises ValueError where torch stays silent #Shorts
3. numpy.squeeze visualized: drop size-1 axes #Shorts

## Description

```
How np.squeeze works: it removes a size-1 axis without moving any values, so a (1, 4) row becomes a (4,) vector, and with no axis every size-1 axis goes. Unlike torch, NumPy raises ValueError if the named axis does not have size 1.

Quiz: What does np.squeeze(np.zeros((3, 4)), axis=0) do?
A) returns (3, 4) unchanged  B) raises ValueError  C) returns shape (4,)
(answer in the video)

Gotcha: Size isn't 1? ValueError. np.squeeze(x, axis=0) → x is (1, 4): gives (4,); np.squeeze(z, axis=0) → z is (3, 4): ValueError.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/squeeze?tab=animate

np.squeeze(x, axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.squeeze, numpy squeeze, numpy.squeeze, size-1 axis, remove dimension, ValueError, array shapes, view, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.squeeze(np.zeros((3, 4)), axis=0) do? A) returns (3, 4) unchanged  B) raises ValueError  C) returns shape (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/squeeze.jpg
- Video: frontend/public/reels/numpy/squeeze.mp4
