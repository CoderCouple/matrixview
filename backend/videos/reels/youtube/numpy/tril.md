# NumPy: tril

## Title (pick one; first = recommended)

1. np.tril in 60 seconds: keep the lower triangle #Shorts  (recommended)
2. np.tril with k=-1 visualized: how many cells survive? #Shorts
3. np.tril on a 1-D array returns a matrix?! #Shorts

## Description

```
How np.tril works: it keeps every cell whose column minus row is at most k and sets the rest to 0, so the shape never changes. With k=-1 on a (4, 4) matrix the main diagonal is cut too, leaving 6 cells. A 1-D input of length n is first copied into every row of an (n, n) matrix.

Quiz: x is (4, 4). How many cells does np.tril(x, k=-1) keep?
A) 4  B) 6  C) 10  D) 16
(answer in the video)

Gotcha: A 1-D input becomes a matrix. np.tril(np.arange(4.)) → shape (4, 4), not (4,); torch.tril(torch.arange(4.)) → an error in torch.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/tril?tab=animate

np.tril(x, k=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.tril, numpy tril, lower triangular, causal mask, np.triu, numpy, array shapes, diagonal offset, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (4, 4). How many cells does np.tril(x, k=-1) keep? A) 4  B) 6  C) 10  D) 16 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/tril.jpg
- Video: frontend/public/reels/numpy/tril.mp4
