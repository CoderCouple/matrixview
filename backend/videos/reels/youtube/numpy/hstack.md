# NumPy: hstack

## Title (pick one; first = recommended)

1. np.hstack in 60 seconds: (2,3) + (2,2) = (2,5) #Shorts  (recommended)
2. np.hstack on vectors gives (6,), not (3, 2)! #Shorts
3. numpy.hstack visualized: b goes to the right of a #Shorts

## Description

```
How np.hstack works: for 2-D arrays it puts b's columns to the right of a, so column counts add and row counts must match: (2, 3) and (2, 2) give (2, 5). On 1-D vectors it joins them end to end; use np.column_stack to pair them as columns.

Quiz: a and b are both (3,). What is np.hstack([a, b]).shape?
A) (3, 2)  B) (2, 3)  C) (6,)  D) (1, 6)
(answer in the video)

Gotcha: Vectors join end to end. np.hstack([x, y]) → (3,) + (3,) → (6,); np.column_stack([x, y]) → (3, 2): two columns.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/hstack?tab=animate

np.hstack([a, b])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.hstack, numpy hstack, np.concatenate, np.column_stack, stack arrays, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a and b are both (3,). What is np.hstack([a, b]).shape? A) (3, 2)  B) (2, 3)  C) (6,)  D) (1, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/hstack.jpg
- Video: frontend/public/reels/numpy/hstack.mp4
