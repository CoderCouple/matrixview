# NumPy: meshgrid

## Title (pick one; first = recommended)

1. np.meshgrid in 60 seconds: why the shape is (len(y), len(x)) #Shorts  (recommended)
2. numpy.meshgrid visualized: X runs across, Y runs down #Shorts
3. np.meshgrid 'xy' vs 'ij' indexing explained #Shorts

## Description

```
How np.meshgrid works: X copies x into every row and Y copies y down every column, so each cell pairs into one (x, y) grid point. With the default indexing='xy' both grids have shape (len(y), len(x)); indexing='ij' gives (len(x), len(y)).

Quiz: len(x) is 4, len(y) is 3. What is np.meshgrid(x, y)[0].shape?
A) (4, 3)  B) (3, 4)  C) (12,)  D) (4, 4)
(answer in the video)

Gotcha: Default indexing is 'xy'. np.meshgrid(x, y) → (2, 3): rows follow y; np.meshgrid(x, y, indexing='ij') → (3, 2): rows follow x.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/meshgrid?tab=animate

np.meshgrid(x, y, indexing='xy')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.meshgrid, numpy meshgrid, numpy.meshgrid, coordinate grid, indexing xy ij, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: len(x) is 4, len(y) is 3. What is np.meshgrid(x, y)[0].shape? A) (4, 3)  B) (3, 4)  C) (12,)  D) (4, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/meshgrid.jpg
- Video: frontend/public/reels/numpy/meshgrid.mp4
