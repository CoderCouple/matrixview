# Matplotlib: legend

## Title (pick one; first = recommended)

1. matplotlib ax.legend in 60 seconds: one entry per label #Shorts  (recommended)
2. How many legend entries for a (3, 4) array? matplotlib visualized #Shorts
3. No artists with labels found: why your legend is empty #Shorts

## Description

```
How matplotlib's ax.legend works: it adds one entry for every artist that was given a label. Three rows plotted as three labelled lines give three entries, even though there are twelve points. Plot without label= and ax.legend() warns that no artists with labels were found and draws an empty key.

Quiz: Y has shape (3, 4); each row is plotted with label=. How many legend entries?
A) 1  B) 4  C) 3  D) 12
(answer in the video)

Gotcha: No label=, no entry. ax.plot(y); ax.legend() → warns: no labels found; ax.plot(y, label='y') → one entry.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/legend?tab=animate

fig, ax = plt.subplots()
for k, row in enumerate(Y):
    ax.plot(row, marker='o', label=f'series {k}')
ax.legend(loc='best')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib legend, ax.legend, legend python, label, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Y has shape (3, 4); each row is plotted with label=. How many legend entries? A) 1  B) 4  C) 3  D) 12 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/legend.jpg
- Video: frontend/public/reels/mpl/legend.mp4
