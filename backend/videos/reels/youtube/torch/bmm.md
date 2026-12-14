# PyTorch: bmm

## Title (pick one; first = recommended)

1. torch.bmm in 60 seconds: one matmul per batch #Shorts  (recommended)
2. Batched matrix multiplication, visualized: (2,2,3) @ (2,3,2) #Shorts
3. torch.bmm never broadcasts! Use matmul instead #Shorts

## Description

```
How torch.bmm works: batch n of a is multiplied with batch n of b, as an ordinary matmul, and batches never mix. The batch sizes must be equal and the inner sizes must match, so (2, 2, 3) with (2, 3, 2) gives (2, 2, 2). bmm needs exactly 3-D inputs and never broadcasts; use torch.matmul to share one matrix across a batch.

Quiz: In torch.bmm(a, b), which matrices make out[1]?
A) a[0] and b[1]  B) a[1] and b[1]  C) all of a with all of b  D) a[1] and b[0]
(answer in the video)

Gotcha: bmm never broadcasts. torch.bmm(a, w) → w is (3, 2): error, needs 3-D; torch.matmul(a, w) → broadcasts w → (2, 2, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/bmm?tab=animate

torch.bmm(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.bmm, bmm, batched matmul, matrix multiplication, torch.matmul, broadcasting, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: In torch.bmm(a, b), which matrices make out[1]? A) a[0] and b[1]  B) a[1] and b[1]  C) all of a with all of b  D) a[1] and b[0] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/bmm.jpg
- Video: frontend/public/reels/torch/bmm.mp4
