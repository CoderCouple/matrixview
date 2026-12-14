# NumPy: exp

## Title (pick one; first = recommended)

1. np.exp in 60 seconds: what is e to the minus one? #Shorts  (recommended)
2. numpy.exp visualized: negatives in, small positives out #Shorts
3. Why np.exp(710.) is inf: the softmax overflow trap #Shorts

## Description

```
How np.exp works: every element goes through the curve e^x on its own, so a (2, 3) array stays (2, 3). Zero becomes exactly 1, negative inputs land between 0 and 1, and in float64 the output overflows to inf just past 709.

Quiz: What is np.exp(-1)?
A) -2.718  B) 0.368  C) -0.368  D) 0.0
(answer in the video)

Gotcha: Big inputs overflow to inf. np.exp(709.) → 8.218e+307; np.exp(710.) → inf, RuntimeWarning.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/exp?tab=animate

np.exp(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.exp, numpy exp, numpy.exp, exponential, elementwise, softmax, overflow, float64, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.exp(-1)? A) -2.718  B) 0.368  C) -0.368  D) 0.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/exp.jpg
- Video: frontend/public/reels/numpy/exp.mp4
