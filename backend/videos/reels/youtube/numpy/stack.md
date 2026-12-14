# NumPy: stack

## Title (pick one; first = recommended)

1. np.stack in 60 seconds: why two (2,3) arrays give (2,2,3) #Shorts  (recommended)
2. np.stack vs np.concatenate: new axis or old one? #Shorts
3. numpy.stack visualized: arrays piled along a new axis #Shorts

## Description

```
How np.stack works: it piles same-shaped arrays along a brand new axis, so out[0] is a and out[1] is b. Two (2, 3) arrays become (2, 2, 3), while np.concatenate would glue them into (4, 3).

Quiz: a and b are both (2, 3). What is np.stack([a, b]).shape?
A) (4, 3)  B) (2, 6)  C) (2, 2, 3)  D) (2, 3, 2)
(answer in the video)

Gotcha: stack adds an axis, concatenate doesn't. np.concatenate([a, b]) → shape (4, 3): no new axis; np.stack([a, b]) → shape (2, 2, 3): a new axis.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/stack?tab=animate

np.stack([a, b], axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.stack, numpy stack, numpy.stack, np.concatenate, new axis, array shapes, numpy, batching, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a and b are both (2, 3). What is np.stack([a, b]).shape? A) (4, 3)  B) (2, 6)  C) (2, 2, 3)  D) (2, 3, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/stack.jpg
- Video: frontend/public/reels/numpy/stack.mp4
