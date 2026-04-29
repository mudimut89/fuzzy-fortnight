import { useState } from 'react'
import { Card, Badge, Btn } from '../components/UI'
import { IconSearch, IconFilter, IconDownload } from '../components/Icons'

const RECORDS = [
  { id: 'PT-0041', name: 'John Mutasa',      date: '26 Apr 2026', severity: 'High',   badge: 'red',   dice: '0.87', by: 'Dr. Twala',  pass: true },
  { id: 'PT-0040', name: 'Sarah Khumalo',    date: '25 Apr 2026', severity: 'Medium', badge: 'amber', dice: '0.82', by: 'Dr. Twala',  pass: true },
  { id: 'PT-0039', name: 'David Ndebele',    date: '24 Apr 2026', severity: 'Low',    badge: 'green', dice: '0.91', by: 'Dr. Gumbo',  pass: true },
  { id: 'PT-0038', name: 'Chipo Lauro',      date: '23 Apr 2026', severity: 'Low',    badge: 'green', dice: '0.78', by: 'Dr. Twala',  pass: false },
  { id: 'PT-0037', name: 'Tatenda Rusike',   date: '22 Apr 2026', severity: 'High',   badge: 'red',   dice: '0.89', by: 'Dr. Gumbo',  pass: true },
  { id: 'PT-0036', name: 'Farai Moyo',       date: '21 Apr 2026', severity: 'Medium', badge: 'amber', dice: '0.83', by: 'Dr. Twala',  pass: true },
]

export default function RecordsSection() {
  const [search, setSearch] = useState('')

  const filtered = RECORDS.filter(r =>
    r.id.toLowerCase().includes(search.toLowerCase()) ||
    r.name.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24 }}>
        <div>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>Patient records</h2>
          <p style={{ color: 'var(--text2)', fontSize: 13, marginTop: 3 }}>All stored analyses — {RECORDS.length} records</p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <div style={{ position: 'relative' }}>
            <span style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text3)', display: 'flex' }}>
              <IconSearch w={14} h={14} />
            </span>
            <input
              type="text"
              placeholder="Search patient..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ paddingLeft: 32, width: 200, fontSize: 13 }}
            />
          </div>
          <Btn variant="outline" style={{ fontSize: 13, gap: 6 }}>
            <IconFilter w={13} h={13} />
            Filter
          </Btn>
          <Btn variant="outline" style={{ fontSize: 13, gap: 6 }}>
            <IconDownload w={13} h={13} />
            Export
          </Btn>
        </div>
      </div>

      <Card noPad>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
          <thead>
            <tr>
              {['Patient ID', 'Name', 'Date', 'Severity', 'Dice', 'Reviewed by', 'Actions'].map(h => (
                <th key={h} style={{
                  textAlign: 'left', padding: '10px 14px',
                  fontSize: 12, fontWeight: 500, color: 'var(--text3)',
                  borderBottom: '1px solid var(--border)', background: 'var(--bg2)',
                }}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filtered.map((r, i) => (
              <tr key={r.id} style={{ borderBottom: i < filtered.length - 1 ? '1px solid var(--border)' : 'none' }}>
                <td style={{ padding: '12px 14px', fontWeight: 500 }}>{r.id}</td>
                <td style={{ padding: '12px 14px' }}>{r.name}</td>
                <td style={{ padding: '12px 14px', color: 'var(--text2)' }}>{r.date}</td>
                <td style={{ padding: '12px 14px' }}><Badge variant={r.badge}>{r.severity}</Badge></td>
                <td style={{ padding: '12px 14px', fontWeight: 500, color: parseFloat(r.dice) >= 0.80 ? 'var(--green)' : 'var(--amber)' }}>
                  {r.dice}
                </td>
                <td style={{ padding: '12px 14px', color: 'var(--text2)' }}>{r.by}</td>
                <td style={{ padding: '12px 14px' }}>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <Btn variant="outline" style={{ padding: '4px 10px', fontSize: 12 }}>View</Btn>
                    <Btn variant="ghost" style={{ padding: '4px 10px', fontSize: 12 }}>
                      <IconDownload w={12} h={12} />
                    </Btn>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {filtered.length === 0 && (
          <div style={{ padding: '32px 24px', textAlign: 'center', color: 'var(--text3)' }}>
            No records match your search.
          </div>
        )}
      </Card>
    </div>
  )
}
