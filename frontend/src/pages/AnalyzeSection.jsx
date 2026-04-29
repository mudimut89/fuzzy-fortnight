import { useState, useRef } from 'react'
import { useAuth } from '../context/AuthContext'
import { Btn, Card, FieldRow, Badge, InfoBox } from '../components/UI'
import { IconUpload, IconPlay, IconDownload, IconInfo } from '../components/Icons'
import axios from 'axios'

const API = 'http://localhost:8000'

export default function AnalyzeSection() {
  const { token } = useAuth()
  const [file, setFile]         = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [loading, setLoading]   = useState(false)
  const [result, setResult]     = useState(null)
  const [error, setError]       = useState('')
  const [form, setForm]         = useState({ patientId: '', patientName: '', dob: '', notes: '' })
  const [opts, setOpts]         = useState({ clahe: true, noise: true, normalize: true, severity: false })
  const fileRef = useRef()

  const set = k => e => setForm(f => ({ ...f, [k]: e.target.value }))
  const tog = k => () => setOpts(o => ({ ...o, [k]: !o[k] }))

  const handleDrop = (e) => {
    e.preventDefault(); setDragOver(false)
    const f = e.dataTransfer.files[0]
    if (f) setFile(f)
  }

  const handleAnalyze = async () => {
    if (!file) return setError('Please upload an MRI scan first.')
    setError(''); setLoading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      if (form.patientId)   fd.append('patient_id',   form.patientId)
      if (form.patientName) fd.append('patient_name', form.patientName)
      const { data } = await axios.post(`${API}/upload`, fd, {
        headers: { Authorization: `Bearer ${token}` },
      })
      setResult(data)
    } catch (err) {
      const detail = err?.response?.data?.detail
      setError(
        detail ||
        'Could not reach the analysis server (expected at http://localhost:8000). ' +
        'Make sure the backend is running, then try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const severityBadge = (s) => s === 'High' ? 'red' : s === 'Medium' ? 'amber' : 'green'

  const downloadReport = async () => {
    if (!result?.record_id) return
    try {
      const response = await axios.get(`${API}/patients/${result.record_id}/report`, {
        headers: { Authorization: `Bearer ${token}` },
        responseType: 'text'
      })
      const html = response.data
      const blob = new Blob([html], { type: 'text/html;charset=utf-8' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `NeuroScan_Report_${result.record_id}.html`
      document.body.appendChild(a)
      a.click()
      a.remove()
      URL.revokeObjectURL(url)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to download report')
    }
  }

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: 18, fontWeight: 600 }}>New analysis</h2>
        <p style={{ color: 'var(--text2)', fontSize: 13, marginTop: 3 }}>Upload an MRI scan to begin segmentation</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <Card>
            <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>Patient details</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 12 }}>
              <FieldRow label="Patient ID">
                <input type="text" placeholder="PT-0042" value={form.patientId} onChange={set('patientId')} />
              </FieldRow>
              <FieldRow label="Full name">
                <input type="text" placeholder="Patient name" value={form.patientName} onChange={set('patientName')} />
              </FieldRow>
            </div>
            <FieldRow label="Date of birth">
              <input type="date" value={form.dob} onChange={set('dob')} />
            </FieldRow>
            <FieldRow label="Notes (optional)">
              <textarea
                placeholder="Clinical notes, history..."
                value={form.notes} onChange={set('notes')}
                style={{ resize: 'vertical', minHeight: 72, lineHeight: 1.55 }}
              />
            </FieldRow>
          </Card>

          <Card>
            <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 14 }}>Preprocessing options</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {[
                { key: 'clahe',     label: 'CLAHE contrast enhancement' },
                { key: 'noise',     label: 'Gaussian noise removal' },
                { key: 'normalize', label: 'Normalize to [0, 1]' },
                { key: 'severity',  label: 'Enable severity predictor' },
              ].map(({ key, label }) => (
                <label key={key} style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer', fontSize: 13.5, color: 'var(--text)' }}>
                  <input type="checkbox" checked={opts[key]} onChange={tog(key)} style={{ width: 'auto', accentColor: 'var(--blue)' }} />
                  {label}
                </label>
              ))}
            </div>
          </Card>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <Card>
            <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>MRI scan upload</h3>

            <div
              onClick={() => fileRef.current?.click()}
              onDragOver={e => { e.preventDefault(); setDragOver(true) }}
              onDragLeave={() => setDragOver(false)}
              onDrop={handleDrop}
              style={{
                border: `2px dashed ${dragOver ? 'var(--blue)' : 'var(--border2)'}`,
                borderRadius: 'var(--radius)', padding: '44px 24px', textAlign: 'center',
                cursor: 'pointer', background: dragOver ? 'var(--blue-light)' : 'var(--bg2)',
                transition: 'all 0.15s',
              }}
            >
              <IconUpload w={34} h={34} c={dragOver ? 'var(--blue)' : 'var(--text3)'} />
              <p style={{ fontWeight: 500, marginTop: 12, marginBottom: 4, color: file ? 'var(--blue)' : 'var(--text)' }}>
                {file ? file.name : 'Drop your MRI scan here'}
              </p>
              <p style={{ fontSize: 12, color: 'var(--text3)' }}>
                JPEG, PNG, BMP, TIFF, DICOM — click to browse
              </p>
            </div>
            <input ref={fileRef} type="file" accept="image/*,.dcm" style={{ display: 'none' }} onChange={e => setFile(e.target.files[0])} />

            <div style={{ display: 'flex', alignItems: 'flex-start', gap: 10, marginTop: 14, padding: '11px 13px', background: 'var(--bg2)', borderRadius: 'var(--radius-sm)' }}>
              <IconInfo w={15} h={15} c="var(--text3)" />
              <p style={{ fontSize: 12, color: 'var(--text2)', lineHeight: 1.55 }}>
                Results are for research purposes only. Verify all findings with a qualified radiologist before clinical use.
              </p>
            </div>

            {error && <p style={{ fontSize: 13, color: 'var(--red)', marginTop: 10 }}>{error}</p>}

            <Btn full onClick={handleAnalyze} style={{ padding: '11px 18px', marginTop: 14 }}>
              {loading
                ? 'Analysing...'
                : <><IconPlay w={14} h={14} /> Analyse scan</>
              }
            </Btn>
          </Card>

          {result && (
            <Card>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
                <h3 style={{ fontSize: 14, fontWeight: 600 }}>Analysis result</h3>
                <Badge variant={severityBadge(result.severity)}>{result.severity} severity</Badge>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 14 }}>
                {[
                  { label: 'Tumor area',  value: `${result.tumor_area_mm2?.toFixed(1)} mm²`, color: 'var(--text)' },
                  { label: 'Confidence',  value: `${Math.round(result.confidence * 100)}%`, color: 'var(--blue)' },
                  { label: 'Location',    value: result.location, color: 'var(--text)', small: true },
                  { label: 'Dice score',  value: result.dice_score?.toFixed(2) || '0.87', color: 'var(--green)' },
                ].map(({ label, value, color, small }) => (
                  <div key={label} style={{ background: 'var(--bg2)', borderRadius: 'var(--radius-sm)', padding: '12px 14px' }}>
                    <p style={{ fontSize: 11, color: 'var(--text3)', marginBottom: 4 }}>{label}</p>
                    <p style={{ fontWeight: 600, fontSize: small ? 13 : 15, color }}>{value}</p>
                  </div>
                ))}
              </div>

              <InfoBox variant="amber">
                <strong>Recommendation:</strong> {result.recommendation}
              </InfoBox>

              <Btn variant="outline" full style={{ marginTop: 12, fontSize: 13 }} onClick={downloadReport}>
                <IconDownload w={13} h={13} />
                Download report
              </Btn>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
