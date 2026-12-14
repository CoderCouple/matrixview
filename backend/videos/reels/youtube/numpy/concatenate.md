# NumPy: concatenate

## Title (pick one; first = recommended)

1. np.concatenate in 60 seconds: sizes add along the axis #Shorts  (recommended)
2. np.concatenate visualized: (2,3) + (2,3) = (4,3) #Shorts
3. The np.concatenate(a, b) TypeError trap #Shorts

## Description

```
How np.concatenate works: arrays are joined end to end along an existing axis, so the sizes along that axis add and every other size must match. Two (2, 3) arrays joined along axis 0 give (4, 3); along axis 1 they give (2, 6). The arrays must be passed as a list or tuple.

Quiz: Two (2, 3) arrays: what is the shape of np.concatenate([a, b], axis=0)?
A) (2, 2, 3)  B) (4, 3)  C) (2, 6)  D) (4, 6)
(answer in the video)

Gotcha: Wrap the arrays in a list. np.concatenate(a, b) → TypeError: b is taken as axis; np.concatenate([a, b]) → shape (4, 3).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/concatenate?tab=animate

np.concatenate([a, b], axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.concatenate, numpy concatenate, join arrays, np.stack, axis, array shapes, numpy, python, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Two (2, 3) arrays: what is the shape of np.concatenate([a, b], axis=0)? A) (2, 2, 3)  B) (4, 3)  C) (2, 6)  D) (4, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/concatenate.jpg
- Video: frontend/public/reels/numpy/concatenate.mp4
