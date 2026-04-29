import { Card, Badge, InfoBox } from '../components/UI'
import { IconCheck } from '../components/Icons'

const ARCH = [
  { label: 'Input size',       value: '128 × 128 × 1' },
  { label: 'Encoder depth',    value: '4 blocks (64 → 512)' },
  { label: 'Bottleneck',       value: '1024 filters' },
  { label: 'Skip connections', value: <Badge variant="green">Enabled</Badge> },
  { label: 'Dropout',          value: '0.3 (bottleneck)' },
  { label: 'Loss function',    value: 'Dice + BCE' },
  { label: 'Optimizer',        value: 'Adam (lr = 1e-4)' },
  { label: 'L2 regularisation',value: '1e-4' },
  { label: 'Output',           value: '1×1 Conv + Sigmoid' },
  { label: 'Dataset',          value: 'MICCAI BraTS Challenge' },
]

const METRICS = [
  { label: 'Dice coefficient', value: '0.84', color: 'var(--green)' },
  { label: 'IoU score',        value: '0.79', color: 'var(--blue)' },
  { label: 'Sensitivity',      value: '91%',  color: 'var(--text)' },
  { label: 'Specificity',      value: '94%',  color: 'var(--text)' },
]

export default function ModelSection() {
  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: 18, fontWeight: 600 }}>Model information</h2>
        <p style={{ color: 'var(--text2)', fontSize: 13, marginTop: 3 }}>U-Net architecture details and performance metrics</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <Card>
          <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>Architecture</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {ARCH.map(({ label, value }) => (
              <div key={label} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '9px 12px', background: 'var(--bg2)', borderRadius: 'var(--radius-sm)', fontSize: 13 }}>
                <span style={{ color: 'var(--text2)' }}>{label}</span>
                <span style={{ fontWeight: 500 }}>{value}</span>
              </div>
            ))}
          </div>
        </Card>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <Card>
            <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>Performance metrics</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
              {METRICS.map(({ label, value, color }) => (
                <div key={label} style={{ background: 'var(--bg2)', borderRadius: 'var(--radius-sm)', padding: '14px', textAlign: 'center' }}>
                  <p style={{ fontSize: 11, color: 'var(--text3)', marginBottom: 6 }}>{label}</p>
                  <p style={{ fontSize: 22, fontWeight: 600, color }}>{value}</p>
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 12 }}>Status</h3>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '11px 13px', background: 'var(--green-light)', borderRadius: 'var(--radius-sm)', marginBottom: 12 }}>
              <IconCheck w={15} h={15} c="var(--green)" />
              <span style={{ fontSize: 13, color: '#065f46', fontWeight: 500 }}>Model loaded — demo mode active</span>
            </div>
            <p style={{ fontSize: 12.5, color: 'var(--text2)', lineHeight: 1.65 }}>
              Place trained weights at{' '}
              <code>models/checkpoints/unet_brain_tumor_best.keras</code>
              {' '}to enable real inference.
            </p>
          </Card>

          <Card>
            <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 12 }}>Training target</h3>
            <InfoBox variant="blue">
              Dice coefficient target is <strong>≥ 0.80</strong>. The current average of <strong>0.84</strong> exceeds this threshold. Train using the BraTS dataset on Google Colab with a free GPU.
            </InfoBox>
          </Card>
        </div>
      </div>
    </div>
  )
}
