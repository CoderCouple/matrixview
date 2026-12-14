# PyTorch: index_select

## Title (pick one; first = recommended)

1. torch.index_select in 60 seconds: pick whole rows by index #Shorts  (recommended)
2. index_select visualized: why repeated indices copy rows twice #Shorts
3. What shape does index_select give? (10, 6) to (3, 6) #Shorts

## Description

```
How torch.index_select works: each entry of a 1-D index copies one whole slice along dim, in the order listed, and repeats are allowed. Only the selected dimension changes, to len(index), so selecting rows [2, 0, 2] of a (3, 4) tensor gives (3, 4).

Quiz: x is (10, 6), idx = [4, 4, 1]. Shape of torch.index_select(x, 0, idx)?
A) (3,)  B) (3, 6)  C) (10, 3)  D) (2, 6)
(answer in the video)

Gotcha: The index must be 1-D. idx = torch.tensor([[2, 0]]) → 2-D: index_select raises an error; idx = torch.tensor([2, 0]) → 1-D: rows 2 and 0, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/index_select?tab=animate

torch.index_select(x, 0, index)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.index_select, index_select, pytorch indexing, select rows, tensor shapes, dim, gather vs index_select, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (10, 6), idx = [4, 4, 1]. Shape of torch.index_select(x, 0, idx)? A) (3,)  B) (3, 6)  C) (10, 3)  D) (2, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/index_select.jpg
- Video: frontend/public/reels/torch/index_select.mp4
