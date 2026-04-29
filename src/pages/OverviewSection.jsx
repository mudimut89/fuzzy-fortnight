import { StatCard, Card, Badge, ProgressBar } from '../components/UI'
import { IconTable, IconFire, IconTrend, IconUsers } from '../components/Icons'

const RECENT = [
  { id: 'PT-0041', name: 'John M.',   date: '26 Apr', severity: 'High',   badge: 'red',   dice: '0.87' },
  { id: 'PT-0040', name: 'Sarah K.',  date: '25 Apr', severity: 'Medium', badge: 'amber', dice: '0.82' },
  { id: 'PT-0039', name: 'David N.',  date: '24 Apr', severity: 'Low',    badge: 'green', dice: '0.91' },
  { id: 'PT-0038', name: 'Chipo L.', date: '23 Apr', severity: 'Low',    badge: 'green', dice: '0.78' },
]

export default function OverviewSection({ onNewScan }) {
  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24 }}>
        <div>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>Overview</h2>
          <p style={{ color: 'var(--text2)', fontSize: 13, marginTop: 3 }}>
            {new Date().toLocaleDateString('en-ZW', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </p>
        </div>
        <button
          onClick={onNewScan}
          style={{
            display: 'inline-flex', alignItems: 'center', gap: 8, padding: '9px 16px',
            background: 'var(--blue)', color: '#fff', border: 'none', borderRadius: 'var(--radius-sm)',
            fontSize: 13.5, fontWeight: 500, cursor: 'pointer',
          }}
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round"><line x1="12" x2="12" y1="5" y2="19"/><line x1="5" x2="19" y1="12" y2="12"/></svg>
          New scan
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 14, marginBottom: 20 }}>
        <StatCard
          label="Total scans"
          value="248"
          sub="+12 this week"
          subColor="var(--green)"
          iconBg="var(--blue-light)"
          icon={<IconTable w={20} h={20} c="var(--blue)" />}
        />
        <StatCard
          label="Positive detections"
          value="61"
          sub="24.6% detection rate"
          iconBg="var(--red-light)"
          icon={<IconFire w={20} h={20} c="var(--red)" />}
        />
        <StatCard
          label="Avg. Dice score"
          value="0.84"
          sub="Above 0.80 target"
          subColor="var(--green)"
          iconBg="var(--green-light)"
          icon={<IconTrend w={20} h={20} c="var(--green)" />}
        />
        <StatCard
          label="Patients analysed"
          value="183"
          sub="Active this month"
          iconBg="var(--blue-light)"
          icon={<IconUsers w={20} h={20} c="var(--blue)" />}
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: 16 }}>
        <Card>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
            <h3 style={{ fontSize: 14, fontWeight: 600 }}>Recent analyses</h3>
            <Badge variant="blue">Last 7 days</Badge>
          </div>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
            <thead>
              <tr>
                {['Patient', 'Date', 'Severity', 'Dice'].map(h => (
                  <th key={h} style={{ textAlign: 'left', padding: '8px 12px', fontSize: 12, fontWeight: 500, color: 'var(--text3)', borderBottom: '1px solid var(--border)', background: 'var(--bg2)' }}>
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {RECENT.map(r => (
                <tr key={r.id} style={{ borderBottom: '1px solid var(--border)' }}>
                  <td style={{ padding: '11px 12px' }}>
                    <p style={{ fontWeight: 500 }}>{r.id}</p>
                    <p style={{ fontSize: 12, color: 'var(--text3)' }}>{r.name}</p>
                  </td>
                  <td style={{ padding: '11px 12px', color: 'var(--text2)' }}>{r.date}</td>
                  <td style={{ padding: '11px 12px' }}><Badge variant={r.badge}>{r.severity}</Badge></td>
                  <td style={{ padding: '11px 12px', fontWeight: 500 }}>{r.dice}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>

        <Card>
          <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 18 }}>Severity distribution</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {[
              { label: 'High',   val: 18, color: 'var(--red)',   text: 'var(--red)' },
              { label: 'Medium', val: 35, color: 'var(--amber)', text: 'var(--amber)' },
              { label: 'Low',    val: 47, color: 'var(--green)', text: 'var(--green)' },
            ].map(({ label, val, color, text }) => (
              <div key={label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                  <span style={{ fontSize: 13, color: 'var(--text2)' }}>{label}</span>
                  <span style={{ fontSize: 13, fontWeight: 500, color: text }}>{val}%</span>
                </div>
                <ProgressBar value={val} color={color} />
              </div>
            ))}
          </div>

          <div style={{ height: 1, background: 'var(--border)', margin: '18px 0' }} />

          <div style={{ background: 'var(--bg2)', borderRadius: 'var(--radius-sm)', padding: 12 }}>
            <p style={{ fontSize: 12.5, color: 'var(--text2)', lineHeight: 1.65 }}>
              Model target: Dice coefficient <strong>0.80</strong>. Current average is{' '}
              <strong style={{ color: 'var(--green)' }}>0.84</strong> — above threshold.
            </p>
          </div>
        </Card>
      </div>
    </div>
  )
}
