# NumPy: broadcast_to

## Title (pick one; first = recommended)

1. np.broadcast_to in 60 seconds: (3, 1) to (3, 4) #Shorts  (recommended)
2. Broadcasting, made visible: np.broadcast_to explained #Shorts
3. Why can't (3,) broadcast to (3, 4)? np.broadcast_to #Shorts

## Description

```
How np.broadcast_to works: shapes line up from the right, and every size-1 axis is stretched by reusing the same memory, so a (3, 1) column becomes a (3, 4) view with nothing copied. The result is read-only; call .copy() to edit it.

Quiz: v.shape == (3,). Which np.broadcast_to(v, shape) works?
A) (3, 1)  B) (3, 4)  C) (4, 3)
(answer in the video)

Gotcha: Read-only view: copy to edit. b[0, 0] = 5 → ValueError: read-only; b = b.copy() → writable (3, 4) array.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/broadcast_to?tab=animate

np.broadcast_to(x, (3, 4))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.broadcast_to, numpy broadcast_to, broadcasting, read-only view, strides, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: v.shape == (3,). Which np.broadcast_to(v, shape) works? A) (3, 1)  B) (3, 4)  C) (4, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/broadcast_to.jpg
- Video: frontend/public/reels/numpy/broadcast_to.mp4
