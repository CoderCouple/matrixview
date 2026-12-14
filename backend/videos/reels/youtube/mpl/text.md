# Matplotlib: text

## Title (pick one; first = recommended)

1. matplotlib ax.text in 60 seconds: label a data point #Shorts  (recommended)
2. Where does ax.text anchor its label? matplotlib visualized #Shorts
3. ax.text(x, y, s): why the order matters #Shorts

## Description

```
How matplotlib's ax.text works: it writes a string at a data position (x, y), and ha and va choose which point of the text box sits there. With k = y.argmax(), the label lands on the highest point, (3, 6). Text doesn't widen the axis limits, and the order is position first, then the string.

Quiz: y = [1, 4, 2, 6, 3], k = y.argmax(), ax.text(k, y[k], 'peak'). Where is the text anchored?
A) (0, 1)  B) (6, 3)  C) (4, 3)  D) (3, 6)
(answer in the video)

Gotcha: x, y, then the string. ax.text(3, 'peak') → TypeError: s missing; ax.text(3, 6, 'peak') → x, y, then text.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/text-annotation/text?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
k = y.argmax()
ax.text(k, y[k], 'peak', ha='center', va='bottom')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib text, ax.text, annotate plot python, label data point, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [1, 4, 2, 6, 3], k = y.argmax(), ax.text(k, y[k], 'peak'). Where is the text anchored? A) (0, 1)  B) (6, 3)  C) (4, 3)  D) (3, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/text.jpg
- Video: frontend/public/reels/mpl/text.mp4
