import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  ArrowLeft,
  Download,
  Share2,
  ChevronDown,
  ChevronUp,
  Loader2,
  Sparkles,
  Beaker,
  Leaf,
  Droplets
} from 'lucide-react'

interface Recommendation {
  product_slug: string
  product_name: string
  category: string
  application_type: string
  rate: string
  timing: string
  rationale: string
  confidence: number
  talking_points: string[]
}

interface RecommendationData {
  session_id: string
  recommendations: Recommendation[]
  scoring_confidence: number
}

// Category icons
const categoryIcons: Record<string, React.ReactNode> = {
  'starter': <Sparkles className="w-5 h-5" />,
  'micronutrient': <Beaker className="w-5 h-5" />,
  'biological': <Leaf className="w-5 h-5" />,
  'foliar': <Droplets className="w-5 h-5" />,
}

export default function Results() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState<RecommendationData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [expandedProduct, setExpandedProduct] = useState<string | null>(null)
  const [downloading, setDownloading] = useState(false)

  useEffect(() => {
    async function fetchResults() {
      try {
        const res = await fetch(`/api/sessions/${sessionId}/recommendation`)
        if (!res.ok) throw new Error('Failed to fetch recommendations')
        const json = await res.json()
        setData(json)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred')
      } finally {
        setLoading(false)
      }
    }

    if (sessionId) {
      fetchResults()
    }
  }, [sessionId])

  const handleDownloadPDF = async () => {
    setDownloading(true)
    try {
      const res = await fetch(`/api/sessions/${sessionId}/pdf`)
      if (!res.ok) throw new Error('Failed to generate PDF')
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `recommendation-${sessionId}.pdf`
      a.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Error downloading PDF:', err)
    } finally {
      setDownloading(false)
    }
  }

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: 'Product Recommendation',
          text: 'Check out this product recommendation from Yield Innovations',
          url: window.location.href,
        })
      } catch (err) {
        console.log('Share cancelled')
      }
    }
  }

  if (loading) {
    return (
      <div className="min-h-dvh flex items-center justify-center bg-white">
        <div className="text-center">
          <Loader2 className="w-8 h-8 text-yi-green spinner mx-auto mb-4" />
          <p className="text-gray-600">Loading recommendations...</p>
        </div>
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="min-h-dvh flex items-center justify-center bg-white p-6">
        <div className="text-center">
          <p className="text-red-500 mb-4">{error || 'No data found'}</p>
          <button
            onClick={() => navigate('/')}
            className="text-yi-green font-medium"
          >
            Return Home
          </button>
        </div>
      </div>
    )
  }

  // Group recommendations by application type
  const groupedRecs = data.recommendations.reduce((acc, rec) => {
    const key = rec.application_type
    if (!acc[key]) acc[key] = []
    acc[key].push(rec)
    return acc
  }, {} as Record<string, Recommendation[]>)

  const slotLabels: Record<string, string> = {
    'in-furrow': 'In-Furrow',
    '2x2': '2x2',
    'sidedress': 'Sidedress',
    'foliar': 'Foliar',
    'hopper': 'Hopper Treatment',
  }

  return (
    <div className="min-h-dvh flex flex-col bg-gray-50 safe-top safe-bottom">
      {/* Header */}
      <div className="sticky top-0 bg-white z-10 border-b border-gray-100">
        <div className="flex items-center justify-between p-4">
          <button
            onClick={() => navigate('/')}
            className="p-2 -ml-2 text-gray-600 btn-press"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <span className="font-medium text-gray-900">Recommendations</span>
          <button
            onClick={handleShare}
            className="p-2 -mr-2 text-gray-600 btn-press"
          >
            <Share2 className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Confidence Banner */}
      <div className="bg-yi-green text-white px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm opacity-80">Match Confidence</p>
            <p className="text-2xl font-bold">
              {Math.round(data.scoring_confidence * 100)}%
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm opacity-80">Products</p>
            <p className="text-2xl font-bold">{data.recommendations.length}</p>
          </div>
        </div>
      </div>

      {/* Recommendations List */}
      <div className="flex-1 p-4 space-y-6">
        {Object.entries(groupedRecs).map(([slot, recs]) => (
          <div key={slot}>
            <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3 px-2">
              {slotLabels[slot] || slot}
            </h2>
            <div className="space-y-3">
              {recs.map(rec => (
                <ProductCard
                  key={rec.product_slug}
                  recommendation={rec}
                  expanded={expandedProduct === rec.product_slug}
                  onToggle={() => setExpandedProduct(
                    expandedProduct === rec.product_slug ? null : rec.product_slug
                  )}
                />
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Download Button */}
      <div className="sticky bottom-0 p-4 bg-white border-t border-gray-100 safe-bottom">
        <button
          onClick={handleDownloadPDF}
          disabled={downloading}
          className="w-full bg-yi-green text-white rounded-xl py-4 px-6 font-semibold
                     flex items-center justify-center gap-2 btn-press
                     disabled:opacity-50"
        >
          {downloading ? (
            <>
              <Loader2 className="w-5 h-5 spinner" />
              <span>Generating PDF...</span>
            </>
          ) : (
            <>
              <Download className="w-5 h-5" />
              <span>Download PDF</span>
            </>
          )}
        </button>
      </div>
    </div>
  )
}

function ProductCard({
  recommendation,
  expanded,
  onToggle
}: {
  recommendation: Recommendation
  expanded: boolean
  onToggle: () => void
}) {
  const confidenceColor = recommendation.confidence >= 0.7
    ? 'bg-green-100 text-green-800'
    : recommendation.confidence >= 0.4
    ? 'bg-yellow-100 text-yellow-800'
    : 'bg-gray-100 text-gray-800'

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <button
        onClick={onToggle}
        className="w-full p-4 text-left btn-press"
      >
        <div className="flex items-start gap-3">
          <div className="w-10 h-10 rounded-lg bg-yi-green/10 text-yi-green
                          flex items-center justify-center flex-shrink-0">
            {categoryIcons[recommendation.category] || <Beaker className="w-5 h-5" />}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <h3 className="font-semibold text-gray-900 truncate">
                {recommendation.product_name}
              </h3>
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${confidenceColor}`}>
                {Math.round(recommendation.confidence * 100)}%
              </span>
            </div>
            <p className="text-sm text-gray-500">
              {recommendation.rate} · {recommendation.timing}
            </p>
          </div>
          <div className="text-gray-400 flex-shrink-0">
            {expanded ? (
              <ChevronUp className="w-5 h-5" />
            ) : (
              <ChevronDown className="w-5 h-5" />
            )}
          </div>
        </div>
      </button>

      {expanded && (
        <div className="px-4 pb-4 pt-2 border-t border-gray-50 animate-slide-up">
          <div className="mb-4">
            <p className="text-sm font-medium text-gray-700 mb-1">Why this product?</p>
            <p className="text-sm text-gray-600">{recommendation.rationale}</p>
          </div>

          {recommendation.talking_points.length > 0 && (
            <div>
              <p className="text-sm font-medium text-gray-700 mb-2">Talking Points</p>
              <ul className="space-y-2">
                {recommendation.talking_points.map((point, i) => (
                  <li key={i} className="flex gap-2 text-sm text-gray-600">
                    <span className="text-yi-green flex-shrink-0">•</span>
                    <span>{point}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
