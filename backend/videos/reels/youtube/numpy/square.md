# NumPy: square

## Title (pick one; first = recommended)

1. np.square in 60 seconds: why -3 and 3 both give 9 #Shorts  (recommended)
2. np.square visualized on the parabola #Shorts
3. np.square int32 overflow: the silent bug #Shorts

## Description

```
How np.square works: it multiplies every element by itself, so the output is never negative and -3 and 3 both become 9. It is elementwise, so the shape and dtype are kept, which means int32 squares can overflow silently.

Quiz: What is np.square(np.array([-3, 3]))?
A) [-9, 9]  B) [9, 9]  C) [-6, 6]
(answer in the video)

Gotcha: int32 squares overflow silently. np.square(np.int32([100000])) → [1410065408]: overflow; np.square(x.astype(np.int64)) → [10000000000].

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/square?tab=animate

np.square(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.square, numpy square, numpy, elementwise, parabola, integer overflow, dtype, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.square(np.array([-3, 3]))? A) [-9, 9]  B) [9, 9]  C) [-6, 6] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/square.jpg
- Video: frontend/public/reels/numpy/square.mp4
