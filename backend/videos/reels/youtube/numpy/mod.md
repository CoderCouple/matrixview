# NumPy: mod

## Title (pick one; first = recommended)

1. np.mod in 60 seconds: why -7 % 3 is 2 #Shorts  (recommended)
2. numpy.mod visualized: remainders with broadcasting #Shorts
3. np.mod vs np.fmod: the sign trap #Shorts

## Description

```
How np.mod works: every element of x is divided by y and the remainder is kept, with y broadcast from the right, so a (3, 4) array mod a (4,) row of divisors gives (3, 4). The result takes the sign of the divisor, so np.mod(-7, 3) is 2, while np.fmod(-7, 3) gives the C-style -1.

Quiz: What is np.mod(-7, 3)?
A) -1  B) 1  C) 2  D) -2
(answer in the video)

Gotcha: Sign follows the divisor. np.mod(-7, 3) → 2, sign of the divisor; np.fmod(-7, 3) → -1, sign of the dividend.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/mod?tab=animate

np.mod(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.mod, numpy mod, numpy remainder, modulo, np.fmod, negative modulo, broadcasting, array shapes, python, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.mod(-7, 3)? A) -1  B) 1  C) 2  D) -2 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/mod.jpg
- Video: frontend/public/reels/numpy/mod.mp4
