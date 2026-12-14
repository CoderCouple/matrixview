# NumPy: round

## Title (pick one; first = recommended)

1. np.round in 60 seconds: why 2.5 rounds to 2 #Shorts  (recommended)
2. NumPy banker's rounding: 0.5 → 0, 1.5 → 2, 2.5 → 2 #Shorts
3. np.round visualized: halves go to even #Shorts

## Description

```
How np.round works: every element snaps to the nearest value, and exact halves go to the even neighbour (round half to even), so 0.5, 1.5 and 2.5 become 0, 2 and 2. It is elementwise and keeps the float dtype; for half-up rounding of non-negative values use np.floor(x + 0.5).

Quiz: What is np.round(np.array([0.5, 1.5, 2.5]))?
A) [1., 2., 3.]  B) [0., 2., 2.]  C) [0., 1., 2.]
(answer in the video)

Gotcha: Need half up? Add 0.5, floor. np.round(2.5) → 2.0: half to even; np.floor(2.5 + 0.5) → 3.0: half up, for x ≥ 0.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/round?tab=animate

np.round(x, 0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.round, numpy round, np.around, banker's rounding, round half to even, rounding, floating point, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.round(np.array([0.5, 1.5, 2.5]))? A) [1., 2., 3.]  B) [0., 2., 2.]  C) [0., 1., 2.] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/round.jpg
- Video: frontend/public/reels/numpy/round.mp4
