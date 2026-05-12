"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Slider } from "@/components/ui/slider"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { EmotionBadge, type Emotion } from "./emotion-badge"
import { EmotionChart } from "./emotion-chart"
import { WaveformLoader, MusicNoteLoader } from "./waveform-loader"
import { AudioPlayer } from "./audio-player"
import { Sparkles, Music2, Wand2, Zap } from "lucide-react"

// When running via Next.js dev server, requests are proxied through next.config.mjs rewrites
// so we use "" (same origin). If connecting directly to FastAPI, use "http://localhost:8000"
const API_BASE = ""

const UKRAINIAN_PLACEHOLDER = `Ой у лузі червона калина похилилася,
Чогось наша славна Україна зажурилася.
А ми тую червону калину підіймемо,
А ми нашу славну Україну, гей-гей, розвеселимо!`

interface EmotionResponse {
  emotion: Emotion
  confidence: number
  all_scores: Record<Emotion, number>
  model_used: string
}

interface MusicResponse {
  audio_url: string
  duration_seconds: number
  model_used: string
  emotion: string
  metadata: {
    prompt: string
    generation_time_s: number
  }
}

const MUSICAL_KEYS = [
  "C major", "C minor", "D major", "D minor", "E major", "E minor",
  "F major", "F minor", "G major", "G minor", "A major", "A minor",
  "B major", "B minor",
]

const LANGUAGES = [
  { value: "uk", label: "Ukrainian" },
  { value: "en", label: "English" },
]

export function MusicGenerator() {
  const [text, setText] = useState("")
  const [isDetecting, setIsDetecting] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)
  const [emotionResult, setEmotionResult] = useState<EmotionResponse | null>(null)
  const [selectedEmotion, setSelectedEmotion] = useState<Emotion | null>(null)
  const [musicResult, setMusicResult] = useState<MusicResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Music parameters
  const [bpm, setBpm] = useState([120])
  const [duration, setDuration] = useState([30])
  const [musicalKey, setMusicalKey] = useState("C major")
  const [language, setLanguage] = useState("uk")

  const detectEmotion = async () => {
    if (!text.trim()) {
      setError("Please enter some text to analyze")
      return
    }

    setIsDetecting(true)
    setError(null)

    try {
      const response = await fetch(`${API_BASE}/api/emotion/detect`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language }),
      })

      if (!response.ok) {
        const errData = await response.json().catch(() => null)
        throw new Error(errData?.detail || `Server error ${response.status}`)
      }

      const data: EmotionResponse = await response.json()
      setEmotionResult(data)
      setSelectedEmotion(data.emotion)
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Unknown error"
      setError(`Emotion detection failed: ${msg}`)
    } finally {
      setIsDetecting(false)
    }
  }

  const generateMusic = async () => {
    if (!selectedEmotion) {
      setError("Please detect an emotion first")
      return
    }

    setIsGenerating(true)
    setError(null)

    try {
      const response = await fetch(`${API_BASE}/api/music/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt: text || `${selectedEmotion} Ukrainian folk song`,
          lyrics: text || undefined,
          emotion: selectedEmotion,
          emotion_confidence: emotionResult?.confidence ?? 1.0,
          bpm: bpm[0],
          key: musicalKey,
          duration_seconds: duration[0],
          language,
          model: "ace_step",
        }),
      })

      if (!response.ok) throw new Error("Failed to generate music")

      const data: MusicResponse = await response.json()
      setMusicResult(data)
    } catch {
      setError("Failed to generate music. Make sure the backend is running.")
    } finally {
      setIsGenerating(false)
    }
  }

  const runFullPipeline = async () => {
    if (!text.trim()) {
      setError("Please enter some text for the full pipeline")
      return
    }

    setIsDetecting(true)
    setIsGenerating(true)
    setError(null)

    try {
      const response = await fetch(`${API_BASE}/api/pipeline/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          prompt: "",
          bpm: bpm[0],
          key: musicalKey,
          duration_seconds: duration[0],
          language,
        }),
      })

      if (!response.ok) throw new Error("Pipeline failed")

      const data = await response.json()
      if (data.emotion) {
        setEmotionResult(data.emotion)
        setSelectedEmotion(data.emotion.emotion)
      }
      if (data.music) {
        setMusicResult(data.music)
      }
    } catch {
      setError("Failed to run full pipeline. Make sure the backend is running.")
    } finally {
      setIsDetecting(false)
      setIsGenerating(false)
    }
  }

  return (
    <div className="space-y-8">
      {/* Text Input Card */}
      <Card className="glass-card border-border/50">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            Lyrics & Text Input
          </CardTitle>
          <CardDescription>
            Enter lyrics, poetry, or any text to analyze its emotional content
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Language selector — determines which models are used */}
          <div className="flex items-center gap-3">
            <Label className="text-sm whitespace-nowrap">Language</Label>
            <Select value={language} onValueChange={setLanguage}>
              <SelectTrigger className="w-48 bg-secondary/30">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {LANGUAGES.map((lang) => (
                  <SelectItem key={lang.value} value={lang.value}>
                    {lang.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <span className="text-xs text-muted-foreground">
              {language === "uk" ? "Emotion: ChatGPT · Music: ACE-Step + LoRA" : "Emotion: DistilBERT · Music: ACE-Step baseline"}
            </span>
          </div>

          <Textarea
            placeholder={language === "uk" ? UKRAINIAN_PLACEHOLDER : "Enter your English lyrics or text here..."}
            value={text}
            onChange={(e) => setText(e.target.value)}
            className="min-h-[150px] bg-secondary/30 border-border/50 resize-none"
          />
          <div className="flex flex-wrap gap-3">
            <Button
              onClick={detectEmotion}
              disabled={isDetecting || !text.trim()}
              className="gap-2"
            >
              {isDetecting ? (
                <MusicNoteLoader className="scale-75" />
              ) : (
                <Wand2 className="h-4 w-4" />
              )}
              Detect Emotion
            </Button>
            <Button
              onClick={runFullPipeline}
              disabled={isDetecting || isGenerating || !text.trim()}
              variant="secondary"
              className="gap-2"
            >
              {(isDetecting || isGenerating) ? (
                <MusicNoteLoader className="scale-75" />
              ) : (
                <Zap className="h-4 w-4" />
              )}
              Full Pipeline
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Error Display */}
      {error && (
        <Card className="glass-card border-destructive/50 bg-destructive/10">
          <CardContent className="py-4">
            <p className="text-destructive text-sm">{error}</p>
          </CardContent>
        </Card>
      )}

      {/* Emotion Results */}
      {(emotionResult || isDetecting) && (
        <Card className="glass-card border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <span className="text-2xl">🎭</span>
              Emotion Analysis
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isDetecting ? (
              <WaveformLoader message="Analyzing emotions..." />
            ) : emotionResult && (
              <div className="space-y-6">
                <div className="flex flex-wrap items-center gap-4">
                  <EmotionBadge
                    emotion={emotionResult.emotion}
                    confidence={emotionResult.confidence}
                  />
                  <div className="text-sm text-muted-foreground">
                    Model: <span className="text-foreground">{emotionResult.model_used}</span>
                  </div>
                </div>

                <div className="space-y-2">
                  <Label>All Emotion Scores</Label>
                  <EmotionChart
                    scores={emotionResult.all_scores}
                    highlightedEmotion={selectedEmotion || emotionResult.emotion}
                  />
                </div>

                <div className="space-y-2">
                  <Label>Override Detected Emotion</Label>
                  <Select
                    value={selectedEmotion || emotionResult.emotion}
                    onValueChange={(value) => setSelectedEmotion(value as Emotion)}
                  >
                    <SelectTrigger className="w-full bg-secondary/30">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="joy">😊 Joy</SelectItem>
                      <SelectItem value="sadness">😢 Sadness</SelectItem>
                      <SelectItem value="anger">😠 Anger</SelectItem>
                      <SelectItem value="fear">😨 Fear</SelectItem>
                      <SelectItem value="love">💕 Love</SelectItem>
                      <SelectItem value="surprise">😮 Surprise</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Music Generation Parameters */}
      {selectedEmotion && (
        <Card className="glass-card border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Music2 className="h-5 w-5 text-primary" />
              Music Generation Parameters
            </CardTitle>
            <CardDescription>
              Customize your generated music
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid md:grid-cols-2 gap-6">
              {/* BPM Slider */}
              <div className="space-y-3">
                <div className="flex justify-between">
                  <Label>BPM (Tempo)</Label>
                  <span className="text-sm text-muted-foreground">{bpm[0]}</span>
                </div>
                <Slider
                  value={bpm}
                  onValueChange={setBpm}
                  min={40}
                  max={240}
                  step={1}
                />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>Slow (40)</span>
                  <span>Fast (240)</span>
                </div>
              </div>

              {/* Duration Slider */}
              <div className="space-y-3">
                <div className="flex justify-between">
                  <Label>Duration (seconds)</Label>
                  <span className="text-sm text-muted-foreground">{duration[0]}s</span>
                </div>
                <Slider
                  value={duration}
                  onValueChange={setDuration}
                  min={5}
                  max={240}
                  step={5}
                />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>5s</span>
                  <span>4 min</span>
                </div>
              </div>

              {/* Musical Key */}
              <div className="space-y-2">
                <Label>Musical Key</Label>
                <Select value={musicalKey} onValueChange={setMusicalKey}>
                  <SelectTrigger className="bg-secondary/30">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {MUSICAL_KEYS.map((key) => (
                      <SelectItem key={key} value={key}>
                        {key}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Language */}
              <div className="space-y-2">
                <Label>Language</Label>
                <Select value={language} onValueChange={setLanguage}>
                  <SelectTrigger className="bg-secondary/30">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {LANGUAGES.map((lang) => (
                      <SelectItem key={lang.value} value={lang.value}>
                        {lang.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            {/* Model selector (placeholder) */}
            <div className="space-y-2">
              <Label>Model</Label>
              <Select value="ace_step" disabled>
                <SelectTrigger className="bg-secondary/30">
                  <SelectValue placeholder="ace_step" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ace_step">ACE Step 1.5 LoRA</SelectItem>
                </SelectContent>
              </Select>
              <p className="text-xs text-muted-foreground">
                More models coming soon
              </p>
            </div>

            <Button
              onClick={generateMusic}
              disabled={isGenerating}
              size="lg"
              className="w-full gap-2"
            >
              {isGenerating ? (
                <>
                  <MusicNoteLoader className="scale-75" />
                  Generating Music...
                </>
              ) : (
                <>
                  <Music2 className="h-5 w-5" />
                  Generate Music
                </>
              )}
            </Button>
          </CardContent>
        </Card>
      )}

      {/* Music Generation Loading */}
      {isGenerating && !musicResult && (
        <Card className="glass-card border-border/50">
          <CardContent className="py-12">
            <WaveformLoader message="Generating your emotional music... This may take a moment." />
          </CardContent>
        </Card>
      )}

      {/* Music Result */}
      {musicResult && (
        <Card className="glass-card border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <span className="text-2xl">🎵</span>
              Generated Music
            </CardTitle>
            <CardDescription>
              Generated in {musicResult.metadata?.generation_time_s?.toFixed(1) ?? "?"}s using {musicResult.model_used}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <AudioPlayer
              src={`${API_BASE}/${musicResult.audio_url}`}
              title={`${musicResult.emotion} - ${musicResult.duration_seconds}s`}
            />
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div className="space-y-1">
                <span className="text-muted-foreground">Emotion</span>
                <p className="font-medium capitalize">{musicResult.emotion}</p>
              </div>
              <div className="space-y-1">
                <span className="text-muted-foreground">Duration</span>
                <p className="font-medium">{musicResult.duration_seconds}s</p>
              </div>
              <div className="space-y-1">
                <span className="text-muted-foreground">Model</span>
                <p className="font-medium">{musicResult.model_used}</p>
              </div>
              <div className="space-y-1">
                <span className="text-muted-foreground">Generation Time</span>
                <p className="font-medium">{musicResult.metadata?.generation_time_s?.toFixed(1) ?? "?"}s</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
