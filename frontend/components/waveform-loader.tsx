"use client"

import { cn } from "@/lib/utils"

interface WaveformLoaderProps {
  className?: string
  message?: string
}

export function WaveformLoader({ className, message = "Processing..." }: WaveformLoaderProps) {
  return (
    <div className={cn("flex flex-col items-center justify-center gap-4", className)}>
      <div className="flex items-end gap-1 h-12">
        {[...Array(5)].map((_, i) => (
          <div
            key={i}
            className="w-2 bg-primary rounded-full waveform-bar"
            style={{
              height: "100%",
              animationDelay: `${i * 0.15}s`,
            }}
          />
        ))}
      </div>
      <p className="text-sm text-muted-foreground animate-pulse">{message}</p>
    </div>
  )
}

export function MusicNoteLoader({ className }: { className?: string }) {
  return (
    <div className={cn("flex items-center justify-center gap-2", className)}>
      <svg
        className="w-6 h-6 text-primary animate-bounce"
        style={{ animationDelay: "0s" }}
        fill="currentColor"
        viewBox="0 0 24 24"
      >
        <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z" />
      </svg>
      <svg
        className="w-5 h-5 text-primary/70 animate-bounce"
        style={{ animationDelay: "0.15s" }}
        fill="currentColor"
        viewBox="0 0 24 24"
      >
        <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z" />
      </svg>
      <svg
        className="w-4 h-4 text-primary/50 animate-bounce"
        style={{ animationDelay: "0.3s" }}
        fill="currentColor"
        viewBox="0 0 24 24"
      >
        <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z" />
      </svg>
    </div>
  )
}
