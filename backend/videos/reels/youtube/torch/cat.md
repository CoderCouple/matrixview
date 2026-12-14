# PyTorch: cat

## Title (pick one; first = recommended)

1. torch.cat in 60 seconds: sizes add along the dim #Shorts  (recommended)
2. torch.cat vs torch.stack: (4,3) or (2,2,3)? #Shorts
3. Concatenate tensors visualized with torch.cat #Shorts

## Description

```
How torch.cat works: tensors are joined end to end along an existing dimension, so the sizes along that dimension add. Two (2, 3) tensors joined along dim 0 give (4, 3); stack would create a new dimension instead.

Quiz: a and b are (2, 3). Shape of torch.cat([a, b], dim=0)?
A) (2, 2, 3)  B) (4, 3)  C) (2, 6)
(answer in the video)

Gotcha: cat joins, stack adds a dim. torch.cat([a, b]) → shape (4, 3); torch.stack([a, b]) → shape (2, 2, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/cat?tab=animate

torch.cat([a, b], dim=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.cat, concatenate, torch.stack, cat vs stack, join tensors, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a and b are (2, 3). Shape of torch.cat([a, b], dim=0)? A) (2, 2, 3)  B) (4, 3)  C) (2, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/cat.jpg
- Video: frontend/public/reels/torch/cat.mp4
