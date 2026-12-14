# PyTorch: sort

## Title (pick one; first = recommended)

1. torch.sort in 60 seconds: sorted values AND where they came from #Shorts  (recommended)
2. torch.sort visualized: bars glide into order #Shorts
3. torch.sort returns a pair! values and indices explained #Shorts

## Description

```
How torch.sort works: each row along dim=1 is sorted ascending, and you get two tensors back, the sorted values and the original index of each one. Nothing is added or removed, so a (2, 4) input gives (2, 4) values and (2, 4) int64 indices.

Quiz: With t = [3., 7., 2., 5.] what is torch.sort(t).indices[0]?
A) 0  B) 2  C) 3
(answer in the video)

Gotcha: sort returns a pair. torch.sort(x) + 1 → TypeError: it's a pair; v, i = torch.sort(x) → values and indices.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/sort?tab=animate

torch.sort(x, dim=1, descending=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sort, sort, pytorch sort, sorting tensors, indices, argsort, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: With t = [3., 7., 2., 5.] what is torch.sort(t).indices[0]? A) 0  B) 2  C) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sort.jpg
- Video: frontend/public/reels/torch/sort.mp4
