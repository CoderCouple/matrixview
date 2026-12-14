# NumPy: roll

## Title (pick one; first = recommended)

1. np.roll in 60 seconds: a circular shift, visualized #Shorts  (recommended)
2. What is np.roll([1, 2, 3, 4], 1)? #Shorts
3. np.roll without axis flattens first! numpy.roll explained #Shorts

## Description

```
How np.roll works: every element shifts along an axis and whatever falls off the end wraps around to the front, so the shape never changes. Without axis, NumPy flattens the array first, so values leak from one row into the next.

Quiz: What is np.roll(np.array([1, 2, 3, 4]), 1)?
A) [2, 3, 4, 1]  B) [4, 1, 2, 3]  C) [0, 1, 2, 3]
(answer in the video)

Gotcha: No axis? It flattens first. np.roll(x, 1, axis=1) → row 0: [3, 0, 1, 2]; np.roll(x, 1) → row 0: [11, 0, 1, 2].

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/roll?tab=animate

np.roll(x, 1, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.roll, numpy roll, numpy.roll, circular shift, wrap around, numpy, array shapes, axis, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.roll(np.array([1, 2, 3, 4]), 1)? A) [2, 3, 4, 1]  B) [4, 1, 2, 3]  C) [0, 1, 2, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/roll.jpg
- Video: frontend/public/reels/numpy/roll.mp4
