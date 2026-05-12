"use client"

import { Heart } from "lucide-react"

export function Footer() {
  return (
    <footer className="border-t border-border/40 py-6 mt-auto">
      <div className="container mx-auto px-4">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <span>Built with</span>
            <Heart className="h-4 w-4 text-pink-500 fill-pink-500" />
            <span>by</span>
            <span className="font-semibold text-foreground">It-Jim girls team</span>
          </div>
          <div className="text-xs text-muted-foreground">
            IT Jim GenAI Course 2026
          </div>
        </div>
        
        {/* Decorative vyshyvanka border */}
        <div className="mt-4 h-1 vyshyvanka-border rounded-full opacity-30" />
      </div>
    </footer>
  )
}
