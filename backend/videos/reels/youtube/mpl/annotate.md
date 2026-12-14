# Matplotlib: annotate

## Title (pick one; first = recommended)

1. matplotlib ax.annotate in 60 seconds: text plus an arrow #Shorts  (recommended)
2. Where does the annotate arrow point? matplotlib visualized #Shorts
3. Why ax.annotate draws no arrow #Shorts

## Description

```
How matplotlib's ax.annotate works: xy is the point being labelled, xytext is where the text sits, and arrowprops draws an arrow between them. Pointing at y.argmax() puts the tip on the peak, at (3, 6) for y = [1, 4, 2, 6, 3]. Without arrowprops there is no arrow, just text.

Quiz: y = [1, 4, 2, 6, 3], k = y.argmax(), ax.annotate('max', xy=(k, y[k]), …). Where is the arrow tip?
A) (3, 6)  B) (4, 6)  C) (6, 3)  D) (3, 4)
(answer in the video)

Gotcha: No arrowprops, no arrow. ax.annotate('max', (3, 6), (3, 4)) → text only, no arrow; arrowprops=dict(arrowstyle='→') → draws the arrow.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/text-annotation/annotate?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
k = y.argmax()
ax.annotate('max', xy=(k, y[k]), xytext=(k, y[k] - (y.max() - y.min()) / 2), ha='center', arrowprops=dict(arrowstyle='→'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib annotate, ax.annotate, arrowprops, matplotlib arrow, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [1, 4, 2, 6, 3], k = y.argmax(), ax.annotate('max', xy=(k, y[k]), …). Where is the arrow tip? A) (3, 6)  B) (4, 6)  C) (6, 3)  D) (3, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/annotate.jpg
- Video: frontend/public/reels/mpl/annotate.mp4
