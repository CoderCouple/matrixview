# PyTorch: dropout

## Title (pick one; first = recommended)

1. Dropout in 60 seconds: why survivors get doubled #Shorts  (recommended)
2. torch dropout visualized: zeros, twos and the same average #Shorts
3. F.dropout keeps dropping at test time?! The training=True trap #Shorts

## Description

```
How dropout works: each element is zeroed with probability p, and every survivor is scaled by 1/(1−p), so with p = 0.5 a tensor of ones becomes zeros and twos with the same average. The shape never changes, and F.dropout defaults to training=True, so pass training=self.training.

Quiz: With p = 0.5, what happens to an element that is **not** dropped?
A) It stays the same  B) It is doubled  C) It is halved  D) It becomes 1
(answer in the video)

Gotcha: F.dropout defaults to training=True. F.dropout(h, 0.5) → still drops in eval mode; F.dropout(h, 0.5, training=self.training) → off after model.eval().

Try it yourself: https://matrixview-puce.vercel.app/pytorch/activation/dropout?tab=animate

F.dropout(x, p=0.5, training=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch dropout, F.dropout, nn.Dropout, dropout, regularization, inverted dropout, model.eval, pytorch, deep learning, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: With p = 0.5, what happens to an element that is **not** dropped? A) It stays the same  B) It is doubled  C) It is halved  D) It becomes 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/dropout.jpg
- Video: frontend/public/reels/torch/dropout.mp4
