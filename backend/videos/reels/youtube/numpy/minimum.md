# NumPy: minimum

## Title (pick one; first = recommended)

1. np.minimum in 60 seconds: a per-column ceiling #Shorts  (recommended)
2. np.minimum vs np.min: compare vs reduce #Shorts
3. numpy.minimum and broadcasting, visualized #Shorts

## Description

```
How np.minimum works: it compares two arrays element by element, after broadcasting, and keeps the smaller value. A (3, 4) array against a (4,) row of caps gives a (3, 4) result, while np.min reduces an axis and treats its second argument as an axis.

Quiz: x is (3, 4). What is np.minimum(x, 0).shape?
A) (3, 4)  B) (4,)  C) a scalar, ()
(answer in the video)

Gotcha: np.min reduces, np.minimum compares. np.min(x, 5) → AxisError: 5 is an axis; np.minimum(x, 5) → caps every value at 5.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/minimum?tab=animate

np.minimum(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.minimum, numpy minimum, np.min, elementwise, broadcasting, clip, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). What is np.minimum(x, 0).shape? A) (3, 4)  B) (4,)  C) a scalar, () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/minimum.jpg
- Video: frontend/public/reels/numpy/minimum.mp4
