# PyTorch: pad

## Title (pick one; first = recommended)

1. F.pad in 60 seconds: a ring of zeros, (1, 3, 3) to (1, 5, 5) #Shorts  (recommended)
2. PyTorch F.pad order: why (1, 2, 0, 0) pads left and right #Shorts
3. torch.nn.functional.pad visualized #Shorts

## Description

```
How F.pad works: it frames the last axes of a tensor, and constant mode fills the frame with zeros, so (1, 3, 3) padded by (1, 1, 1, 1) becomes (1, 5, 5). The pad list starts from the last axis: the first pair is left and right, the second pair is top and bottom.

Quiz: x is (1, 4, 4). What does F.pad(x, (1, 2, 0, 0)) pad?
A) 1 row on top, 2 at the bottom  B) 1 column left, 2 right  C) 1 on every side
(answer in the video)

Gotcha: Pads start from the last axis. F.pad(x, (1, 2, 0, 0)) → left 1, right 2: (1, 3, 6); F.pad(x, (0, 0, 1, 2)) → top 1, bottom 2: (1, 6, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/pad?tab=animate

F.pad(x, (1, 1, 1, 1), mode='constant')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
F.pad, torch.nn.functional.pad, padding, zero padding, pytorch, convolution, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 4, 4). What does F.pad(x, (1, 2, 0, 0)) pad? A) 1 row on top, 2 at the bottom  B) 1 column left, 2 right  C) 1 on every side Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/pad.jpg
- Video: frontend/public/reels/torch/pad.mp4
