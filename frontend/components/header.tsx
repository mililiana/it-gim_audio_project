"use client"

import { Music } from "lucide-react"

export function Header() {
  return (
    <header className="sticky top-0 z-50 w-full border-b border-border/40 backdrop-blur-xl bg-background/80">
      <div className="container mx-auto px-4 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="relative">
            <div className="absolute inset-0 bg-primary/30 blur-lg rounded-full" />
            <div className="relative bg-primary/20 p-2 rounded-xl border border-primary/30">
              <Music className="h-6 w-6 text-primary" />
            </div>
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">
              MoodMelody
            </h1>
            <p className="text-xs text-muted-foreground">
              Emotion-Aware Music Generation
            </p>
          </div>
        </div>
        
        {/* Decorative vyshyvanka pattern */}
        <div className="hidden md:flex items-center gap-1 opacity-50">
          {[...Array(8)].map((_, i) => (
            <div
              key={i}
              className="w-1.5 h-1.5 rounded-sm"
              style={{
                backgroundColor: i % 2 === 0 ? "oklch(0.6 0.22 25)" : "oklch(0.7 0.15 280)",
              }}
            />
          ))}
        </div>
      </div>
    </header>
  )
}
