"use client"

import { cn } from "@/lib/utils"

export type Emotion = "joy" | "sadness" | "anger" | "fear" | "love" | "surprise"

const emotionConfig: Record<Emotion, { bg: string; text: string; glow: string; label: string }> = {
  joy: {
    bg: "bg-yellow-500/20",
    text: "text-yellow-400",
    glow: "shadow-yellow-500/30",
    label: "Joy",
  },
  sadness: {
    bg: "bg-blue-500/20",
    text: "text-blue-400",
    glow: "shadow-blue-500/30",
    label: "Sadness",
  },
  anger: {
    bg: "bg-red-500/20",
    text: "text-red-400",
    glow: "shadow-red-500/30",
    label: "Anger",
  },
  fear: {
    bg: "bg-purple-500/20",
    text: "text-purple-400",
    glow: "shadow-purple-500/30",
    label: "Fear",
  },
  love: {
    bg: "bg-pink-500/20",
    text: "text-pink-400",
    glow: "shadow-pink-500/30",
    label: "Love",
  },
  surprise: {
    bg: "bg-orange-500/20",
    text: "text-orange-400",
    glow: "shadow-orange-500/30",
    label: "Surprise",
  },
}

interface EmotionBadgeProps {
  emotion: Emotion
  confidence: number
  className?: string
}

export function EmotionBadge({ emotion, confidence, className }: EmotionBadgeProps) {
  const config = emotionConfig[emotion]
  
  return (
    <div
      className={cn(
        "inline-flex items-center gap-2 px-4 py-2 rounded-full border",
        "backdrop-blur-sm shadow-lg",
        config.bg,
        config.text,
        config.glow,
        "border-current/20",
        className
      )}
    >
      <span className="font-semibold">{config.label}</span>
      <span className="text-sm opacity-80">{(confidence * 100).toFixed(1)}%</span>
    </div>
  )
}

export function EmotionIcon({ emotion, className }: { emotion: Emotion; className?: string }) {
  const icons: Record<Emotion, string> = {
    joy: "😊",
    sadness: "😢",
    anger: "😠",
    fear: "😨",
    love: "💕",
    surprise: "😮",
  }
  
  return <span className={className}>{icons[emotion]}</span>
}

export { emotionConfig }
