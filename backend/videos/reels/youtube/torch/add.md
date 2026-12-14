# PyTorch: add

## Title (pick one; first = recommended)

1. torch.add in 60 seconds: broadcasting (3,4) + (4,) #Shorts  (recommended)
2. Broadcasting explained: why (3,4) + (4,) works #Shorts
3. Which tensor addition fails? Broadcasting rules #Shorts

## Description

```
How torch.add broadcasts: shapes are lined up from the right; a missing or size-1 dimension stretches to match. A (3, 4) matrix plus a (4,) vector reuses the vector for every row and gives (3, 4).

Quiz: Which addition raises a shape error?
A) (3, 4) + (4,)  B) (3, 4) + (3, 1)  C) (3, 4) + (3,)
(answer in the video)

Gotcha: Shapes align from the right. x + torch.ones(3) → error: 4 vs 3; x + torch.ones(3, 1) → one value per row.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/add?tab=animate

torch.add(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.add, broadcasting, tensor addition, shape mismatch, unsqueeze, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Which addition raises a shape error? A) (3, 4) + (4,)  B) (3, 4) + (3, 1)  C) (3, 4) + (3,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/add.jpg
- Video: frontend/public/reels/torch/add.mp4
