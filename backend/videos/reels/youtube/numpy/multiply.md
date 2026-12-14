# NumPy: multiply

## Title (pick one; first = recommended)

1. np.multiply in 60 seconds: a times table from (3,1) * (1,4) #Shorts  (recommended)
2. NumPy * is not matmul: (2,3) * (3,2) is an error #Shorts
3. numpy.multiply and broadcasting, visualized #Shorts

## Description

```
How np.multiply works: it multiplies matching cells, with no sum, after broadcasting the shapes from the right. A (3, 1) column times a (1, 4) row stretches into a (3, 4) times table, while (2, 3) * (3, 2) fails to broadcast; use @ for the matrix product.

Quiz: x is (2, 3), y is (3, 2). What does x * y do?
A) Matrix product, (2, 2)  B) Gives shape (3, 3)  C) Raises a broadcasting error
(answer in the video)

Gotcha: * is not matmul. x * y  # (2, 3) * (3, 2) → ValueError: can't broadcast; x @ y → matrix product, (2, 2).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/multiply?tab=animate

np.multiply(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.multiply, numpy multiply, elementwise multiplication, broadcasting, outer product, matmul, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3), y is (3, 2). What does x * y do? A) Matrix product, (2, 2)  B) Gives shape (3, 3)  C) Raises a broadcasting error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/multiply.jpg
- Video: frontend/public/reels/numpy/multiply.mp4
