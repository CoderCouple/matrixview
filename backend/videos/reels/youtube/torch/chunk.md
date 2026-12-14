# PyTorch: chunk

## Title (pick one; first = recommended)

1. torch.chunk in 60 seconds: why 5 into 2 gives sizes 3 and 2 #Shorts  (recommended)
2. torch.chunk visualized: cut a tensor into pieces #Shorts
3. torch.chunk(4) on 6 elements gives only 3 pieces! #Shorts

## Description

```
How torch.chunk works: it cuts a tensor into a number of pieces along one dimension, and each piece is a view, not a copy. chunk(x, 2, dim=1) turns a (2, 4) tensor into two (2, 2) pieces. The piece size rounds up, so 5 elements give sizes 3 and 2, and 6 elements into 4 give only 3 pieces.

Quiz: What does torch.arange(5).chunk(2) return?
A) two pieces of 2.5  B) sizes 3 and 2  C) sizes 2 and 3  D) an error
(answer in the video)

Gotcha: The piece size rounds up. torch.arange(5).chunk(2) → sizes 3 and 2; torch.arange(6).chunk(4) → only 3 pieces: 2, 2, 2.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/chunk?tab=animate

torch.chunk(x, 2, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.chunk, chunk, pytorch, split tensor, tensor shapes, views, torch.split, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.arange(5).chunk(2) return? A) two pieces of 2.5  B) sizes 3 and 2  C) sizes 2 and 3  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/chunk.jpg
- Video: frontend/public/reels/torch/chunk.mp4
