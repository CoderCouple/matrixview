# PyTorch: conv1d

## Title (pick one; first = recommended)

1. conv1d in 60 seconds: a sliding window, visualized #Shorts  (recommended)
2. Why is conv1d's output shorter? L - k + 1 explained #Shorts
3. F.conv1d needs (N, C, L): the shape trap #Shorts

## Description

```
How torch.nn.functional.conv1d works: a kernel slides along the sequence, and at each position the values under it are multiplied by the weights and added up. Without padding the output length is L - k + 1, so a length-6 signal with a width-3 kernel gives 4 outputs.

Quiz: x is (1, 1, 6), w is (1, 1, 3). Output length of F.conv1d(x, w)?
A) 6  B) 4  C) 3  D) 8
(answer in the video)

Gotcha: Needs (N, C, L), not (L,). F.conv1d(torch.arange(6.), w) → RuntimeError: input is 1-D; x = torch.arange(6.).reshape(1, 1, 6) → (N, C_in, L).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/conv1d?tab=animate

F.conv1d(x, weight, stride=1, padding=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
conv1d, F.conv1d, torch.nn.functional, 1d convolution, sliding window, kernel, padding, tensor shapes, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 1, 6), w is (1, 1, 3). Output length of F.conv1d(x, w)? A) 6  B) 4  C) 3  D) 8 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/conv1d.jpg
- Video: frontend/public/reels/torch/conv1d.mp4
