# Matplotlib: twinx

## Title (pick one; first = recommended)

1. matplotlib twinx in 60 seconds: two y axes, one x #Shorts  (recommended)
2. How many axes after ax.twinx()? matplotlib visualized #Shorts
3. Why your twinx line is blue too #Shorts

## Description

```
How matplotlib's ax.twinx works: it adds a second Axes in the same box, sharing x, with its own y axis on the right, so bars and a line in different units fit on one chart. The figure then holds two axes. The twin starts its own colour cycle, so pass a colour to tell the series apart.

Quiz: ax.bar(...), ax2 = ax.twinx(), ax2.plot(...). What is len(fig.axes)?
A) 1  B) 2  C) 3  D) 4
(answer in the video)

Gotcha: The twin restarts the colours. ax2.plot(temp) → blue again (C0); ax2.plot(temp, color='C1') → orange: easy to tell apart.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/figure-layout/twinx?tab=animate

fig, ax = plt.subplots()
ax.bar(range(len(units)), units)
ax2 = ax.twinx()
ax2.plot(range(len(temp)), temp, marker='o')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib twinx, ax.twinx, secondary y axis, dual axis chart, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.bar(...), ax2 = ax.twinx(), ax2.plot(...). What is len(fig.axes)? A) 1  B) 2  C) 3  D) 4 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/twinx.jpg
- Video: frontend/public/reels/mpl/twinx.mp4
