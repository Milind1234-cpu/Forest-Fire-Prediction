import React, { useState, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, Minus, RefreshCw } from 'lucide-react'
import GlassCard from '../components/GlassCard'
import LineChart from '../components/LineChart'
import BarChart from '../components/BarChart'
import LoadingSpinner from '../components/LoadingSpinner'
import { getForecast } from '../utils/api'
import { RISK_LEVELS } from '../utils/constants'

const TrendIndicator = ({ direction }) => {
  if (direction === 'increasing') return (
    <div className="flex items-center gap-1 text-ember-red">
      <TrendingUp size={16} />
      <span className="text-sm font-semibold">Rising Risk</span>
    </div>
  )
  if (direction === 'decreasing') return (
    <div className="flex items-center gap-1 text-safe-green">
      <TrendingDown size={16} />
      <span className="text-sm font-semibold">Falling Risk</span>
    </div>
  )
  return (
    <div className="flex items-center gap-1 text-smoke-gray">
      <Minus size={16} />
      <span className="text-sm font-semibold">Stable</span>
    </div>
  )
}

const Forecasting = () => {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [days, setDays] = useState(7)
  const [lastUpdated, setLastUpdated] = useState(null)

  const loadForecast = useCallback(async (numDays = days) => {
    setLoading(true)
    setError('')
    try {
      const result = await getForecast(numDays)
      setData(result)
      setLastUpdated(new Date())
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [days])

  useEffect(() => { loadForecast() }, [])

  const handleDaysChange = (newDays) => {
    setDays(newDays)
    loadForecast(newDays)
  }

  const chartData = (data?.forecasts ?? []).map(f => ({
    date: f.date?.slice(5) ?? '',
    risk_score: f.risk_score,
    upper: f.confidence_upper,
    lower: f.confidence_lower,
  }))

  const seasonalData = Object.entries(data?.seasonal_trends ?? {}).map(([season, val]) => ({
    name: season.charAt(0).toUpperCase() + season.slice(1),
    value: val,
  }))

  const forecasts = data?.forecasts ?? []
  const maxRisk = forecasts.length ? forecasts.reduce((m, f) => f.risk_score > m.risk_score ? f : m, forecasts[0]) : {}
  const minRisk = forecasts.length ? forecasts.reduce((m, f) => f.risk_score < m.risk_score ? f : m, forecasts[0]) : {}
  const avgRisk = forecasts.length ? (forecasts.reduce((s, f) => s + f.risk_score, 0) / forecasts.length).toFixed(1) : '—'

  return (
    <div className="p-6 space-y-6">
      {/* Controls */}
      <GlassCard padding="p-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-smoke-gray text-xs">Forecast days:</span>
            <div className="flex gap-1">
              {[3, 7, 14].map(d => (
                <button
                  key={d}
                  onClick={() => handleDaysChange(d)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                    days === d ? 'bg-fire-orange text-white' : 'bg-white/10 text-smoke-gray hover:bg-white/20'
                  }`}
                >
                  {d} days
                </button>
              ))}
            </div>
          </div>
          <div className="flex items-center gap-3">
            {lastUpdated && (
              <span className="text-smoke-gray text-xs">
                Updated {lastUpdated.toLocaleTimeString()}
              </span>
            )}
            <button
              onClick={() => loadForecast()}
              disabled={loading}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-smoke-gray text-xs transition-colors disabled:opacity-50"
            >
              <RefreshCw size={12} className={loading ? 'animate-spin' : ''} />
              Refresh
            </button>
          </div>
        </div>
        {error && <p className="mt-2 text-ember-red text-xs bg-ember-red/10 p-2 rounded-lg">{error}</p>}
      </GlassCard>

      {/* Summary stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <GlassCard padding="p-4" className="text-center">
          <p className="text-smoke-gray text-xs mb-1">Trend</p>
          <TrendIndicator direction={data?.trend_direction} />
        </GlassCard>
        <GlassCard padding="p-4" className="text-center">
          <p className="text-smoke-gray text-xs mb-1">Avg Risk Score</p>
          <p className="text-2xl font-bold text-fire-orange">{avgRisk}</p>
        </GlassCard>
        <GlassCard padding="p-4" className="text-center">
          <p className="text-smoke-gray text-xs mb-1">Peak Day</p>
          <p className="text-white font-semibold text-sm">{maxRisk?.date?.slice(5) ?? '—'}</p>
          <p className="font-bold text-xs mt-0.5" style={{ color: RISK_LEVELS[maxRisk?.risk_level]?.color || '#A8B5A2' }}>
            {maxRisk?.risk_level ?? '—'} ({maxRisk?.risk_score ?? 0})
          </p>
        </GlassCard>
        <GlassCard padding="p-4" className="text-center">
          <p className="text-smoke-gray text-xs mb-1">Lowest Risk Day</p>
          <p className="text-white font-semibold text-sm">{minRisk?.date?.slice(5) ?? '—'}</p>
          <p className="font-bold text-xs mt-0.5" style={{ color: RISK_LEVELS[minRisk?.risk_level]?.color || '#A8B5A2' }}>
            {minRisk?.risk_level ?? '—'} ({minRisk?.risk_score ?? 0})
          </p>
        </GlassCard>
      </div>

      {/* Forecast chart */}
      <GlassCard padding="p-5">
        <div className="flex items-center justify-between mb-4">
          <p className="text-white font-semibold text-sm">{days}-Day Fire Risk Forecast</p>
          <TrendIndicator direction={data?.trend_direction} />
        </div>
        {loading ? (
          <LoadingSpinner isLoading={true} message="Generating forecast…" />
        ) : (
          <LineChart
            data={chartData}
            dataKey="risk_score"
            xKey="date"
            confidenceLower="lower"
            confidenceUpper="upper"
            color="#FF6B35"
          />
        )}
      </GlassCard>

      {/* Daily cards */}
      {!loading && forecasts.length > 0 && (
        <div className={`grid gap-3 ${days <= 7 ? 'grid-cols-2 sm:grid-cols-4 lg:grid-cols-7' : 'grid-cols-2 sm:grid-cols-4 lg:grid-cols-7'}`}>
          {forecasts.map((f, i) => {
            const rStyle = RISK_LEVELS[f.risk_level] || RISK_LEVELS['No Risk']
            return (
              <motion.div
                key={f.date}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.04 }}
              >
                <GlassCard padding="p-3" className="text-center">
                  <p className="text-smoke-gray text-[10px] mb-1">{f.date?.slice(5)}</p>
                  <p className="text-xl font-bold" style={{ color: rStyle.color }}>{f.risk_score}</p>
                  <p className="text-[10px] font-semibold mt-0.5" style={{ color: rStyle.color }}>{f.risk_level}</p>
                  <p className="text-smoke-gray text-[9px] mt-1">{f.confidence_lower}–{f.confidence_upper}</p>
                </GlassCard>
              </motion.div>
            )
          })}
        </div>
      )}

      {/* Seasonal trends */}
      <GlassCard padding="p-5">
        <BarChart data={seasonalData} dataKey="value" xKey="name" color="#52B788" title="Seasonal Fire Frequency Index" />
      </GlassCard>
    </div>
  )
}

export default Forecasting
