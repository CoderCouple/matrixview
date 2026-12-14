# PyTorch: sub

## Title (pick one; first = recommended)

1. torch.sub in 60 seconds: broadcasting (3,4) - (4,) #Shorts  (recommended)
2. Subtract a vector from every row: torch.sub visualized #Shorts
3. Why uint8 0 - 1 = 255 in PyTorch #Shorts

## Description

```
How torch.sub works: each output cell is x minus y at the same position, with shapes broadcast from the right. A (3, 4) matrix minus a (4,) vector takes the same vector away from every row and gives (3, 4). Watch out: unsigned 8-bit integers wrap around instead of going negative.

Quiz: x is (5, 3). Which y subtracts one value per column?
A) (5,)  B) (3,)  C) (5, 1)
(answer in the video)

Gotcha: uint8 wraps around. x.to(torch.uint8) - 1 → 0 wraps to 255; x - 1 → int64: 0 gives -1.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/sub?tab=animate

torch.sub(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sub, subtraction, broadcasting, tensor shapes, uint8 overflow, pytorch, centering data, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (5, 3). Which y subtracts one value per column? A) (5,)  B) (3,)  C) (5, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sub.jpg
- Video: frontend/public/reels/torch/sub.mp4
