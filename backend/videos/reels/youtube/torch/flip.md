# PyTorch: flip

## Title (pick one; first = recommended)

1. torch.flip in 60 seconds: mirror a tensor along any dim #Shorts  (recommended)
2. torch.flip visualized: dims=[1] reverses every row #Shorts
3. Why x[::-1] fails in PyTorch (use torch.flip) #Shorts

## Description

```
How torch.flip works: it reverses the order of elements along each dim you list, so dims=[1] reads every row of a (2, 4) tensor right to left. The shape never changes, and unlike NumPy, PyTorch returns a copy. Flipping both axes is a 180 degree rotation, and negative-step slicing like x[::-1] raises a ValueError.

Quiz: What does torch.flip(x, dims=[0, 1]) give for a matrix?
A) Its transpose  B) A 180° rotation  C) The original matrix  D) A 90° rotation
(answer in the video)

Gotcha: No negative steps in torch. x[::-1] → ValueError: step must be › 0; x.flip(0) → reverses dim 0.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/flip?tab=animate

torch.flip(x, (1,))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.flip, pytorch flip, reverse tensor, flip tensor, dims, negative stride, tensor shapes, pytorch, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.flip(x, dims=[0, 1]) give for a matrix? A) Its transpose  B) A 180° rotation  C) The original matrix  D) A 90° rotation Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/flip.jpg
- Video: frontend/public/reels/torch/flip.mp4
