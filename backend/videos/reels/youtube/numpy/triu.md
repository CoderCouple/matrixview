# NumPy: triu

## Title (pick one; first = recommended)

1. np.triu in 60 seconds: keep the upper triangle #Shorts  (recommended)
2. np.triu on a 1-D array gives a 4x4 matrix?! #Shorts
3. numpy.triu with k=1 visualized, cell by cell #Shorts

## Description

```
How np.triu works: a cell keeps its value when its column is at least its row plus k, and every other cell becomes 0. The shape never changes, (4, 4) stays (4, 4), but a 1-D input of length n is first turned into an (n, n) matrix.

Quiz: What is the shape of np.triu(np.arange(4.))?
A) (4,)  B) (4, 4)  C) (1, 4)  D) an error
(answer in the video)

Gotcha: 1-D input becomes a square. np.triu(np.arange(4.)) → shape (4, 4), not an error; torch.triu(torch.arange(4.)) → error: needs 2 dimensions.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/triu?tab=animate

np.triu(x, k=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.triu, numpy triu, numpy.triu, upper triangular, causal mask, array shapes, numpy, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the shape of np.triu(np.arange(4.))? A) (4,)  B) (4, 4)  C) (1, 4)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/triu.jpg
- Video: frontend/public/reels/numpy/triu.mp4
