import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { MusicGenerator } from "@/components/music-generator"

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      
      <main className="flex-1">
        {/* Hero Section */}
        <section className="relative py-12 md:py-20 overflow-hidden">
          {/* Decorative background elements */}
          <div className="absolute inset-0 overflow-hidden pointer-events-none">
            <div className="absolute top-20 left-10 w-72 h-72 bg-primary/5 rounded-full blur-3xl" />
            <div className="absolute bottom-20 right-10 w-96 h-96 bg-pink-500/5 rounded-full blur-3xl" />
          </div>
          
          <div className="container mx-auto px-4 relative">
            {/* Hero Content */}
            <div className="text-center mb-12 max-w-3xl mx-auto">
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 border border-primary/20 text-primary text-sm mb-6">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-primary"></span>
                </span>
                AI-Powered Music Generation
              </div>
              
              <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-balance mb-6">
                Transform{" "}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-yellow-400 via-pink-500 to-purple-500">
                  Emotions
                </span>{" "}
                into{" "}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-500 via-blue-500 to-cyan-400">
                  Music
                </span>
              </h1>
              
              <p className="text-lg text-muted-foreground text-pretty max-w-2xl mx-auto">
                MoodMelody analyzes the emotional content of your lyrics and text, 
                then generates unique music that perfectly captures those feelings. 
                Perfect for content creators, filmmakers, and musicians.
              </p>
            </div>

            {/* Feature Pills */}
            <div className="flex flex-wrap justify-center gap-3 mb-12">
              {[
                { emoji: "🎭", label: "Emotion Detection" },
                { emoji: "🎵", label: "AI Music Generation" },
                { emoji: "🇺🇦", label: "Ukrainian Language Support" },
                { emoji: "⚡", label: "Fast Processing" },
              ].map((feature) => (
                <div
                  key={feature.label}
                  className="flex items-center gap-2 px-4 py-2 rounded-full bg-secondary/50 border border-border/50 text-sm"
                >
                  <span>{feature.emoji}</span>
                  <span>{feature.label}</span>
                </div>
              ))}
            </div>

            {/* Main Generator */}
            <div className="max-w-4xl mx-auto">
              <MusicGenerator />
            </div>
          </div>
        </section>
      </main>
      
      <Footer />
    </div>
  )
}
