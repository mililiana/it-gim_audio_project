"use client"

import { type Emotion, emotionConfig } from "./emotion-badge"

interface EmotionChartProps {
  scores: Record<Emotion, number>
  highlightedEmotion?: Emotion
}

const emotionColors: Record<Emotion, string> = {
  joy: "#facc15",
  sadness: "#3b82f6",
  anger: "#ef4444",
  fear: "#a855f7",
  love: "#ec4899",
  surprise: "#f97316",
}

export function EmotionChart({ scores, highlightedEmotion }: EmotionChartProps) {
  const emotions = Object.entries(scores) as [Emotion, number][]
  const maxScore = Math.max(...emotions.map(([, score]) => score))

  return (
    <div className="space-y-3">
      {emotions.map(([emotion, score]) => {
        const isHighlighted = emotion === highlightedEmotion
        const percentage = (score / maxScore) * 100
        const config = emotionConfig[emotion]
        
        return (
          <div key={emotion} className="space-y-1">
            <div className="flex justify-between text-sm">
              <span className={isHighlighted ? config.text : "text-muted-foreground"}>
                {config.label}
              </span>
              <span className={isHighlighted ? config.text : "text-muted-foreground"}>
                {(score * 100).toFixed(1)}%
              </span>
            </div>
            <div className="h-2 bg-secondary/50 rounded-full overflow-hidden">
              <div
                className="h-full rounded-full transition-all duration-500 ease-out"
                style={{
                  width: `${percentage}%`,
                  backgroundColor: emotionColors[emotion],
                  opacity: isHighlighted ? 1 : 0.5,
                }}
              />
            </div>
          </div>
        )
      })}
    </div>
  )
}
