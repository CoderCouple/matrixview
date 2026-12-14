# PyTorch: squeeze

## Title (pick one; first = recommended)

1. torch.squeeze in 60 seconds: (1, 3) to (3,) #Shorts  (recommended)
2. torch.squeeze on a non-size-1 axis does nothing, silently #Shorts
3. squeeze() with no dim can eat your batch axis #Shorts

## Description

```
How torch.squeeze works: it removes a size-1 axis without moving any values, so a (1, 3) row becomes a (3,) vector, and the result is a view. Squeezing an axis that isn't size 1 is a silent no-op, and squeeze() with no dim removes every size-1 axis, including a batch of one.

Quiz: x.shape == (2, 3). What does x.squeeze(0) return?
A) an error  B) shape (3,)  C) shape (2, 3), unchanged  D) shape (6,)
(answer in the video)

Gotcha: No dim? Every size-1 axis goes. x.squeeze() → (1, 1, 8, 8) → (8, 8); x.squeeze(0) → (1, 1, 8, 8) → (1, 8, 8).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/squeeze?tab=animate

torch.squeeze(x, 0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.squeeze, squeeze, pytorch squeeze, size-1 axis, remove dimension, batch dimension, tensor shapes, view, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x.shape == (2, 3). What does x.squeeze(0) return? A) an error  B) shape (3,)  C) shape (2, 3), unchanged  D) shape (6,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/squeeze.jpg
- Video: frontend/public/reels/torch/squeeze.mp4
