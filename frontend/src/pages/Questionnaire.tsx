import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, ArrowRight, Check, Loader2 } from 'lucide-react'

// Questionnaire steps
const STEPS = [
  { id: 'farm', title: 'Farm Info', fields: ['farm_name', 'farmer_name', 'total_acres'] },
  { id: 'crop', title: 'Crop', fields: ['crop_type'] },
  { id: 'equipment', title: 'Equipment', fields: ['equipment', 'sprayer_ownership'] },
  { id: 'current', title: 'Current Products', fields: ['current_in_furrow', 'current_2x2', 'current_sidedress'] },
  { id: 'soil', title: 'Soil Data', fields: ['phosphorus', 'potassium', 'organic_matter', 'cec'] },
] as const

type CropType = 'corn' | 'soybeans' | 'wheat'
type EquipmentType = 'in_furrow' | 'two_by_two' | 'sidedress' | 'y_drop' | 'foliar_sprayer' | 'hopper_treatment'
type SprayerOwnership = 'owns' | 'custom_applicator' | 'third_party_retailer' | 'none'

interface FormData {
  farm_name: string
  farmer_name: string
  total_acres: number
  crop_type: CropType
  equipment: EquipmentType[]
  sprayer_ownership: SprayerOwnership
  current_in_furrow: string
  current_2x2: string
  current_sidedress: string
  nitrogen_approach: string
  disease_pressure: string
  // Soil data
  phosphorus: number
  potassium: number
  organic_matter: number
  cec: number
}

const initialFormData: FormData = {
  farm_name: '',
  farmer_name: '',
  total_acres: 0,
  crop_type: 'corn',
  equipment: [],
  sprayer_ownership: 'owns',
  current_in_furrow: '',
  current_2x2: '',
  current_sidedress: '',
  nitrogen_approach: 'sidedress',
  disease_pressure: 'moderate',
  phosphorus: 0,
  potassium: 0,
  organic_matter: 0,
  cec: 0,
}

export default function Questionnaire() {
  const navigate = useNavigate()
  const [currentStep, setCurrentStep] = useState(0)
  const [formData, setFormData] = useState<FormData>(initialFormData)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const step = STEPS[currentStep]
  const isFirstStep = currentStep === 0
  const isLastStep = currentStep === STEPS.length - 1
  const progress = ((currentStep + 1) / STEPS.length) * 100

  const handleNext = () => {
    if (isLastStep) {
      handleSubmit()
    } else {
      setCurrentStep(s => s + 1)
    }
  }

  const handleBack = () => {
    if (isFirstStep) {
      navigate('/')
    } else {
      setCurrentStep(s => s - 1)
    }
  }

  const handleSubmit = async () => {
    setIsSubmitting(true)
    try {
      // Create session
      const sessionRes = await fetch('/api/sessions/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
      })
      const session = await sessionRes.json()

      // Submit questionnaire
      await fetch(`/api/sessions/${session.id}/questionnaire`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          farm_name: formData.farm_name,
          farmer_name: formData.farmer_name,
          total_acres: formData.total_acres,
          crop_type: formData.crop_type,
          equipment: formData.equipment,
          sprayer_ownership: formData.sprayer_ownership,
          current_in_furrow: formData.current_in_furrow || null,
          current_2x2: formData.current_2x2 || null,
          current_sidedress_additive: formData.current_sidedress || null,
          nitrogen_approach: formData.nitrogen_approach,
          disease_pressure: formData.disease_pressure,
        }),
      })

      // Submit soil data
      await fetch(`/api/sessions/${session.id}/soil`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          phosphorus_ppm: formData.phosphorus,
          potassium_ppm: formData.potassium,
          organic_matter_pct: formData.organic_matter,
          cec: formData.cec,
        }),
      })

      // Run pipeline
      await fetch(`/api/sessions/${session.id}/run`, {
        method: 'POST',
      })

      // Navigate to results
      navigate(`/results/${session.id}`)
    } catch (error) {
      console.error('Error submitting questionnaire:', error)
      setIsSubmitting(false)
    }
  }

  const updateField = <K extends keyof FormData>(field: K, value: FormData[K]) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  const toggleEquipment = (equip: EquipmentType) => {
    setFormData(prev => ({
      ...prev,
      equipment: prev.equipment.includes(equip)
        ? prev.equipment.filter(e => e !== equip)
        : [...prev.equipment, equip]
    }))
  }

  return (
    <div className="min-h-dvh flex flex-col bg-white safe-top safe-bottom">
      {/* Header */}
      <div className="sticky top-0 bg-white z-10 border-b border-gray-100">
        <div className="flex items-center justify-between p-4">
          <button
            onClick={handleBack}
            className="p-2 -ml-2 text-gray-600 btn-press"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <span className="font-medium text-gray-900">{step.title}</span>
          <div className="w-9" /> {/* Spacer for centering */}
        </div>

        {/* Progress bar */}
        <div className="h-1 bg-gray-100">
          <div
            className="h-full bg-yi-green transition-all duration-300 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Form Content */}
      <div className="flex-1 p-6 animate-slide-in" key={step.id}>
        {step.id === 'farm' && (
          <FarmStep formData={formData} updateField={updateField} />
        )}
        {step.id === 'crop' && (
          <CropStep formData={formData} updateField={updateField} />
        )}
        {step.id === 'equipment' && (
          <EquipmentStep
            formData={formData}
            updateField={updateField}
            toggleEquipment={toggleEquipment}
          />
        )}
        {step.id === 'current' && (
          <CurrentProductsStep formData={formData} updateField={updateField} />
        )}
        {step.id === 'soil' && (
          <SoilStep formData={formData} updateField={updateField} />
        )}
      </div>

      {/* Footer */}
      <div className="sticky bottom-0 p-6 bg-gradient-to-t from-white via-white to-white/80 safe-bottom">
        <button
          onClick={handleNext}
          disabled={isSubmitting}
          className="group w-full bg-yi-green hover:bg-yi-green-dark text-white
                     rounded-2xl p-4 font-semibold btn-press relative overflow-hidden
                     shadow-[0_8px_30px_-12px_rgba(26,71,42,0.4)]
                     hover:shadow-[0_12px_40px_-12px_rgba(26,71,42,0.5)]
                     transition-all duration-300
                     disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-yi-green"
        >
          {/* Subtle gradient overlay */}
          <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent" />

          <div className="relative flex items-center justify-center gap-2">
            {isSubmitting ? (
              <>
                <Loader2 className="w-5 h-5 spinner" />
                <span>Generating...</span>
              </>
            ) : isLastStep ? (
              <>
                <Check className="w-5 h-5" />
                <span>Get Recommendations</span>
              </>
            ) : (
              <>
                <span>Continue</span>
                <ArrowRight className="w-5 h-5 group-hover:translate-x-0.5 transition-transform" />
              </>
            )}
          </div>
        </button>
      </div>
    </div>
  )
}

// Step Components
function FarmStep({ formData, updateField }: {
  formData: FormData
  updateField: <K extends keyof FormData>(field: K, value: FormData[K]) => void
}) {
  return (
    <div className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Farm Name
        </label>
        <input
          type="text"
          value={formData.farm_name}
          onChange={e => updateField('farm_name', e.target.value)}
          placeholder="e.g., Smith Family Farm"
          className="w-full px-4 py-3 border border-gray-200 rounded-xl
                     focus:border-yi-green focus:ring-1 focus:ring-yi-green"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Farmer Name
        </label>
        <input
          type="text"
          value={formData.farmer_name}
          onChange={e => updateField('farmer_name', e.target.value)}
          placeholder="e.g., John Smith"
          className="w-full px-4 py-3 border border-gray-200 rounded-xl
                     focus:border-yi-green focus:ring-1 focus:ring-yi-green"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Total Acres
        </label>
        <input
          type="number"
          value={formData.total_acres || ''}
          onChange={e => updateField('total_acres', parseInt(e.target.value) || 0)}
          placeholder="e.g., 1500"
          className="w-full px-4 py-3 border border-gray-200 rounded-xl
                     focus:border-yi-green focus:ring-1 focus:ring-yi-green"
        />
      </div>
    </div>
  )
}

function CropStep({ formData, updateField }: {
  formData: FormData
  updateField: <K extends keyof FormData>(field: K, value: FormData[K]) => void
}) {
  const crops: { value: CropType; label: string; emoji: string }[] = [
    { value: 'corn', label: 'Corn', emoji: '🌽' },
    { value: 'soybeans', label: 'Soybeans', emoji: '🫛' },
    { value: 'wheat', label: 'Wheat', emoji: '🌾' },
  ]

  return (
    <div className="space-y-3">
      <p className="text-gray-600 mb-4">What crop is this recommendation for?</p>
      {crops.map(crop => (
        <button
          key={crop.value}
          onClick={() => updateField('crop_type', crop.value)}
          className={`w-full p-4 rounded-xl border-2 text-left flex items-center gap-4 btn-press
            ${formData.crop_type === crop.value
              ? 'border-yi-green bg-yi-green/5'
              : 'border-gray-200'
            }`}
        >
          <span className="text-2xl">{crop.emoji}</span>
          <span className="font-medium text-gray-900">{crop.label}</span>
          {formData.crop_type === crop.value && (
            <Check className="w-5 h-5 text-yi-green ml-auto" />
          )}
        </button>
      ))}
    </div>
  )
}

function EquipmentStep({ formData, updateField, toggleEquipment }: {
  formData: FormData
  updateField: <K extends keyof FormData>(field: K, value: FormData[K]) => void
  toggleEquipment: (equip: EquipmentType) => void
}) {
  const equipmentOptions: { value: EquipmentType; label: string }[] = [
    { value: 'in_furrow', label: 'In-Furrow' },
    { value: 'two_by_two', label: '2x2' },
    { value: 'sidedress', label: 'Sidedress' },
    { value: 'y_drop', label: 'Y-Drop' },
    { value: 'foliar_sprayer', label: 'Foliar Sprayer' },
    { value: 'hopper_treatment', label: 'Hopper Treatment' },
  ]

  const sprayerOptions: { value: SprayerOwnership; label: string }[] = [
    { value: 'owns', label: 'Own sprayer' },
    { value: 'custom_applicator', label: 'Custom applicator' },
    { value: 'third_party_retailer', label: 'Third-party retailer' },
    { value: 'none', label: 'No sprayer access' },
  ]

  return (
    <div className="space-y-8">
      <div>
        <p className="font-medium text-gray-900 mb-3">Application Equipment</p>
        <p className="text-sm text-gray-500 mb-4">Select all that apply</p>
        <div className="space-y-2">
          {equipmentOptions.map(equip => (
            <label
              key={equip.value}
              className={`flex items-center gap-3 p-4 rounded-xl border-2 cursor-pointer btn-press
                ${formData.equipment.includes(equip.value)
                  ? 'border-yi-green bg-yi-green/5'
                  : 'border-gray-200'
                }`}
            >
              <input
                type="checkbox"
                checked={formData.equipment.includes(equip.value)}
                onChange={() => toggleEquipment(equip.value)}
                className="sr-only"
              />
              <div className={`w-5 h-5 rounded border-2 flex items-center justify-center
                ${formData.equipment.includes(equip.value)
                  ? 'bg-yi-green border-yi-green'
                  : 'border-gray-300'
                }`}
              >
                {formData.equipment.includes(equip.value) && (
                  <Check className="w-3 h-3 text-white" />
                )}
              </div>
              <span className="font-medium text-gray-900">{equip.label}</span>
            </label>
          ))}
        </div>
      </div>

      <div>
        <p className="font-medium text-gray-900 mb-3">Sprayer Access</p>
        <div className="space-y-2">
          {sprayerOptions.map(option => (
            <label
              key={option.value}
              className={`flex items-center gap-3 p-4 rounded-xl border-2 cursor-pointer btn-press
                ${formData.sprayer_ownership === option.value
                  ? 'border-yi-green bg-yi-green/5'
                  : 'border-gray-200'
                }`}
            >
              <input
                type="radio"
                name="sprayer"
                checked={formData.sprayer_ownership === option.value}
                onChange={() => updateField('sprayer_ownership', option.value)}
                className="sr-only"
              />
              <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center
                ${formData.sprayer_ownership === option.value
                  ? 'border-yi-green'
                  : 'border-gray-300'
                }`}
              >
                {formData.sprayer_ownership === option.value && (
                  <div className="w-2.5 h-2.5 rounded-full bg-yi-green" />
                )}
              </div>
              <span className="font-medium text-gray-900">{option.label}</span>
            </label>
          ))}
        </div>
      </div>
    </div>
  )
}

function CurrentProductsStep({ formData, updateField }: {
  formData: FormData
  updateField: <K extends keyof FormData>(field: K, value: FormData[K]) => void
}) {
  return (
    <div className="space-y-6">
      <p className="text-gray-600">
        What products is the farmer currently using? (Optional - helps with upgrade recommendations)
      </p>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Current In-Furrow
        </label>
        <input
          type="text"
          value={formData.current_in_furrow}
          onChange={e => updateField('current_in_furrow', e.target.value)}
          placeholder="e.g., 10-34-0"
          className="w-full px-4 py-3 border border-gray-200 rounded-xl
                     focus:border-yi-green focus:ring-1 focus:ring-yi-green"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Current 2x2
        </label>
        <input
          type="text"
          value={formData.current_2x2}
          onChange={e => updateField('current_2x2', e.target.value)}
          placeholder="e.g., UAN 28%"
          className="w-full px-4 py-3 border border-gray-200 rounded-xl
                     focus:border-yi-green focus:ring-1 focus:ring-yi-green"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Current Sidedress Additive
        </label>
        <input
          type="text"
          value={formData.current_sidedress}
          onChange={e => updateField('current_sidedress', e.target.value)}
          placeholder="e.g., Thio-Sul, ATS"
          className="w-full px-4 py-3 border border-gray-200 rounded-xl
                     focus:border-yi-green focus:ring-1 focus:ring-yi-green"
        />
      </div>
    </div>
  )
}

function SoilStep({ formData, updateField }: {
  formData: FormData
  updateField: <K extends keyof FormData>(field: K, value: FormData[K]) => void
}) {
  return (
    <div className="space-y-6">
      <p className="text-gray-600">
        Enter soil test values to personalize recommendations
      </p>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Phosphorus (ppm)
          </label>
          <input
            type="number"
            value={formData.phosphorus || ''}
            onChange={e => updateField('phosphorus', parseFloat(e.target.value) || 0)}
            placeholder="e.g., 25"
            className="w-full px-4 py-3 border border-gray-200 rounded-xl
                       focus:border-yi-green focus:ring-1 focus:ring-yi-green"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Potassium (ppm)
          </label>
          <input
            type="number"
            value={formData.potassium || ''}
            onChange={e => updateField('potassium', parseFloat(e.target.value) || 0)}
            placeholder="e.g., 180"
            className="w-full px-4 py-3 border border-gray-200 rounded-xl
                       focus:border-yi-green focus:ring-1 focus:ring-yi-green"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Organic Matter (%)
          </label>
          <input
            type="number"
            step="0.1"
            value={formData.organic_matter || ''}
            onChange={e => updateField('organic_matter', parseFloat(e.target.value) || 0)}
            placeholder="e.g., 3.5"
            className="w-full px-4 py-3 border border-gray-200 rounded-xl
                       focus:border-yi-green focus:ring-1 focus:ring-yi-green"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            CEC
          </label>
          <input
            type="number"
            step="0.1"
            value={formData.cec || ''}
            onChange={e => updateField('cec', parseFloat(e.target.value) || 0)}
            placeholder="e.g., 12"
            className="w-full px-4 py-3 border border-gray-200 rounded-xl
                       focus:border-yi-green focus:ring-1 focus:ring-yi-green"
          />
        </div>
      </div>
    </div>
  )
}
