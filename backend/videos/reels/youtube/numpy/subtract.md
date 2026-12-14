# NumPy: subtract

## Title (pick one; first = recommended)

1. np.subtract in 60 seconds: why x - x.mean(axis=1) fails #Shorts  (recommended)
2. numpy subtract with broadcasting, visualized #Shorts
3. Centering rows in NumPy? You need keepdims=True #Shorts

## Description

```
How np.subtract works: x - y is computed element by element, and y broadcasts when shapes line up from the right, so (3, 4) - (4,) gives (3, 4). Subtracting row means fails because (3,) aligns with the 4 columns; keepdims=True gives (3, 1), which broadcasts correctly.

Quiz: x is (3, 4). What does x - x.mean(axis=1) do?
A) Centers each row  B) Centers each column  C) Raises an error
(answer in the video)

Gotcha: Row means need keepdims. x - x.mean(axis=1) → ValueError: (3,4) vs (3,); x - x.mean(axis=1, keepdims=True) → (3, 1) broadcasts → (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/subtract?tab=animate

np.subtract(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.subtract, numpy subtract, numpy.subtract, broadcasting, keepdims, mean centering, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). What does x - x.mean(axis=1) do? A) Centers each row  B) Centers each column  C) Raises an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/subtract.jpg
- Video: frontend/public/reels/numpy/subtract.mp4
