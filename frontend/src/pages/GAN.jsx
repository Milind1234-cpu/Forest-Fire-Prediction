import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { Zap, RefreshCw } from 'lucide-react'
import GlassCard from '../components/GlassCard'
import BarChart from '../components/BarChart'
import LoadingSpinner from '../components/LoadingSpinner'
import { generateScenario } from '../utils/api'

const MOCK_SCENARIO = {
  scenario: { temperature: 42.5, humidity: 12.0, wind_speed: 35.0, rainfall: 0.0, fwi: 45.0 },
  extreme_type: 'high_temperature_low_humidity',
  comparison: {
    real_mean: { temperature: 28.5, humidity: 45.0, wind_speed: 12.0, rainfall: 2.1, fwi: 20.3 },
    generated_mean: { temperature: 41.2, humidity: 15.3, wind_speed: 32.1, rainfall: 0.2, fwi: 43.8 },
  },
  distribution_similarity: 0.88,
}

const FEATURE_LABELS = {
  temperature: 'Temperature (°C)',
  humidity: 'Humidity (%)',
  wind_speed: 'Wind Speed (m/s)',
  rainfall: 'Rainfall (mm)',
  fwi: 'FWI Index',
}

const EXTREME_TYPE_LABELS = {
  high_temperature_low_humidity: 'High Temp + Low Humidity',
  high_wind: 'High Wind Event',
  extreme_fwi: 'Extreme FWI',
  general_extreme: 'General Extreme',
  drought_conditions: 'Drought Conditions',
}

const DataTable = ({ title, data, color }) => (
  <div>
    <p className="text-xs font-semibold mb-2" style={{ color }}>{title}</p>
    <div className="space-y-1.5">
      {Object.entries(data).map(([key, val]) => (
        <div key={key} className="flex justify-between items-center p-2 rounded-lg bg-white/5">
          <span className="text-smoke-gray text-xs">{FEATURE_LABELS[key] || key}</span>
          <span className="text-white text-xs font-semibold">{typeof val === 'number' ? val.toFixed(2) : val}</span>
        </div>
      ))}
    </div>
  </div>
)

const GAN = () => {
  const [scenario, setScenario] = useState(MOCK_SCENARIO)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [history, setHistory] = useState([MOCK_SCENARIO])

  const handleGenerate = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await generateScenario()
      if (!data || !data.scenario) {
        throw new Error('Invalid response from GAN service')
      }
      setScenario(data)
      setHistory(prev => [data, ...prev.slice(0, 4)])
    } catch (e) {
      console.error('GAN Generation Error:', e)
      setError(e.message || 'Failed to generate scenario')
      // Generate a slightly varied mock with full comparison data
      const varied = {
        ...MOCK_SCENARIO,
        scenario: {
          temperature: 38 + Math.random() * 8,
          humidity: 8 + Math.random() * 15,
          wind_speed: 25 + Math.random() * 15,
          rainfall: Math.random() * 0.5,
          fwi: 38 + Math.random() * 15,
        },
        extreme_type: ['high_temperature_low_humidity', 'high_wind', 'extreme_fwi'][Math.floor(Math.random() * 3)],
        // Ensure comparison data is present
        comparison: {
          real_mean: MOCK_SCENARIO.comparison.real_mean,
          generated_mean: {
            temperature: 38 + Math.random() * 8,
            humidity: 8 + Math.random() * 15,
            wind_speed: 25 + Math.random() * 15,
            rainfall: Math.random() * 0.5,
            fwi: 38 + Math.random() * 15,
          },
        },
        distribution_similarity: 0.65 + Math.random() * 0.25,
      }
      setScenario(varied)
      setHistory(prev => [varied, ...prev.slice(0, 4)])
    } finally {
      setLoading(false)
    }
  }

  // Distribution comparison chart data
  const distData = scenario?.comparison?.real_mean
    ? Object.keys(scenario.comparison.real_mean).map(key => ({
        name: key.replace(/_/g, ' ').slice(0, 8),
        real: parseFloat(scenario.comparison.real_mean[key]?.toFixed?.(1) ?? 0),
        generated: parseFloat(scenario.comparison.generated_mean?.[key]?.toFixed?.(1) ?? 0),
      }))
    : []

  return (
    <div className="p-6 space-y-6">
      {/* Generate button + status */}
      <GlassCard padding="p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-white font-semibold text-sm">Synthetic Extreme Fire Scenario Generator</p>
            <p className="text-smoke-gray text-xs mt-1">
              Uses CTGAN to generate rare extreme fire weather scenarios for preparedness training
            </p>
          </div>
          <button
            onClick={handleGenerate}
            disabled={loading}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-fire-orange hover:bg-fire-orange/80 disabled:opacity-50 text-white font-semibold text-sm transition-colors"
          >
            {loading ? <RefreshCw size={16} className="animate-spin" /> : <Zap size={16} />}
            {loading ? 'Generating…' : 'Generate Scenario'}
          </button>
        </div>
        {error && <p className="mt-2 text-ember-red text-xs">{error} (mock scenario shown)</p>}
      </GlassCard>

      {loading ? (
        <LoadingSpinner isLoading={true} message="Generating extreme scenario…" />
      ) : scenario && (
        <>
          {/* Scenario type badge */}
          <div className="flex items-center gap-3">
            <span className="px-4 py-2 rounded-full bg-ember-red/20 text-ember-red text-sm font-semibold border border-ember-red/30">
              {EXTREME_TYPE_LABELS[scenario.extreme_type] || scenario.extreme_type}
            </span>
            <span className="text-smoke-gray text-xs">
              Distribution similarity: {((scenario.distribution_similarity ?? 0) * 100).toFixed(0)}%
            </span>
          </div>

          {/* Side-by-side comparison */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <GlassCard padding="p-5">
              <DataTable
                title="Generated Extreme Scenario"
                data={scenario.scenario}
                color="#E63946"
              />
            </GlassCard>

            <GlassCard padding="p-5">
              {scenario.comparison && (
                <div className="space-y-4">
                  <DataTable
                    title="Real Data Mean"
                    data={scenario.comparison.real_mean}
                    color="#52B788"
                  />
                  <DataTable
                    title="Generated Data Mean"
                    data={scenario.comparison.generated_mean}
                    color="#FF6B35"
                  />
                </div>
              )}
            </GlassCard>
          </div>

          {/* Distribution comparison chart */}
          <GlassCard padding="p-5">
            <p className="text-white font-semibold text-sm mb-4">Distribution Comparison: Real vs Generated</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div>
                <p className="text-safe-green text-xs font-medium mb-2">Real Data Means</p>
                <BarChart
                  data={distData.map(d => ({ name: d.name, value: d.real }))}
                  dataKey="value"
                  xKey="name"
                  color="#52B788"
                />
              </div>
              <div>
                <p className="text-ember-red text-xs font-medium mb-2">Generated Scenario</p>
                <BarChart
                  data={distData.map(d => ({ name: d.name, value: d.generated }))}
                  dataKey="value"
                  xKey="name"
                  color="#E63946"
                />
              </div>
            </div>
          </GlassCard>

          {/* History */}
          {history.length > 1 && (
            <GlassCard padding="p-5">
              <p className="text-white font-semibold text-sm mb-4">Generation History</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                {history.slice(0, 4).map((h, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: i * 0.05 }}
                    className="p-3 rounded-xl bg-white/5 border border-white/5"
                  >
                    <p className="text-ember-red text-[10px] font-semibold mb-2">
                      {EXTREME_TYPE_LABELS[h.extreme_type]?.slice(0, 20) || h.extreme_type}
                    </p>
                    {Object.entries(h.scenario).slice(0, 3).map(([k, v]) => (
                      <div key={k} className="flex justify-between text-[10px]">
                        <span className="text-smoke-gray">{k.replace(/_/g, ' ')}</span>
                        <span className="text-white">{typeof v === 'number' ? v.toFixed(1) : v}</span>
                      </div>
                    ))}
                  </motion.div>
                ))}
              </div>
            </GlassCard>
          )}
        </>
      )}
    </div>
  )
}

export default GAN
