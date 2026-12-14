# PyTorch: permute

## Title (pick one; first = recommended)

1. torch.permute in 60 seconds: why (2,3,4) becomes (4,2,3) #Shorts  (recommended)
2. permute visualized: each entry names an OLD axis #Shorts
3. Why .view() fails after permute #Shorts

## Description

```
How torch.permute works: each entry in dims names the old axis that goes in that new position, so x.permute(2, 0, 1) turns a (2, 3, 4) tensor into (4, 2, 3). Nothing is computed; the result is a non-contiguous view, so use reshape instead of view afterwards.

Quiz: x is (2, 3, 4). What is x.permute(2, 0, 1).shape?
A) (3, 4, 2)  B) (4, 2, 3)  C) (4, 3, 2)  D) an error
(answer in the video)

Gotcha: .view fails after permute. x.permute(2, 0, 1).view(-1) → RuntimeError: not contiguous; x.permute(2, 0, 1).reshape(-1) → works (copies).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/permute?tab=animate

torch.permute(x, (2, 0, 1))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.permute, permute, pytorch, tensor axes, channels first, contiguous, view vs reshape, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3, 4). What is x.permute(2, 0, 1).shape? A) (3, 4, 2)  B) (4, 2, 3)  C) (4, 3, 2)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/permute.jpg
- Video: frontend/public/reels/torch/permute.mp4
