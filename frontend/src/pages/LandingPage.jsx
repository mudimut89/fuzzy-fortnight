import {
  IconBrain, IconLayers, IconZap, IconClipboard,
  IconShield, IconFileDown, IconTable,
  IconUploadCloud, IconCpu, IconActivity,
} from '../components/Icons'

export default function LandingPage({ onNavigate }) {
  const acc      = '#1a56db'
  const accLight = '#ebf3ff'

  /* ── Logo mark shared between navbar & footer ── */
  const LogoMark = ({ size = 32 }) => (
    <div style={{
      width: size, height: size, background: acc,
      borderRadius: Math.round(size * 0.25),
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      flexShrink: 0,
    }}>
      <IconBrain w={Math.round(size * 0.55)} h={Math.round(size * 0.55)} c="#fff" />
    </div>
  )

  /* ── Feature card – icon is now an SVG component ── */
  const Feature = ({ Icon, title, desc }) => (
    <div
      style={{
        background: '#fff', border: '1px solid #e5e7eb',
        borderRadius: 12, padding: '22px 24px',
        transition: 'box-shadow 0.2s, transform 0.2s',
      }}
      onMouseOver={e => {
        e.currentTarget.style.boxShadow = '0 6px 24px rgba(26,86,219,0.10)'
        e.currentTarget.style.transform = 'translateY(-3px)'
      }}
      onMouseOut={e => {
        e.currentTarget.style.boxShadow = 'none'
        e.currentTarget.style.transform = 'none'
      }}
    >
      <div style={{
        width: 44, height: 44, borderRadius: 10,
        background: accLight, display: 'flex',
        alignItems: 'center', justifyContent: 'center',
        marginBottom: 14,
      }}>
        <Icon w={22} h={22} c={acc} />
      </div>
      <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 6, color: '#111827' }}>{title}</h3>
      <p style={{ fontSize: 13, color: '#6b7280', lineHeight: 1.65 }}>{desc}</p>
    </div>
  )

  /* ── Step in "How it works" ── */
  const Step = ({ num, Icon, title, desc }) => (
    <div style={{ textAlign: 'center', flex: 1, padding: '0 16px' }}>
      <div style={{
        width: 56, height: 56, borderRadius: '50%', background: acc,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        margin: '0 auto 14px', boxShadow: '0 4px 14px rgba(26,86,219,0.25)',
      }}>
        <Icon w={24} h={24} c="#fff" />
      </div>
      <div style={{
        width: 24, height: 24, borderRadius: '50%',
        background: accLight, color: acc,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontWeight: 700, fontSize: 11, margin: '-8px auto 10px',
        border: `2px solid ${acc}`,
      }}>{num}</div>
      <h4 style={{ fontSize: 14, fontWeight: 600, marginBottom: 6, color: '#111827' }}>{title}</h4>
      <p style={{ fontSize: 13, color: '#6b7280', lineHeight: 1.6 }}>{desc}</p>
    </div>
  )

  return (
    <div style={{ fontFamily: "'DM Sans', system-ui, sans-serif", color: '#111827', overflowX: 'hidden' }}>

      {/* ── NAVBAR ── */}
      <nav style={{
        position: 'sticky', top: 0, zIndex: 100,
        background: 'rgba(255,255,255,0.92)', backdropFilter: 'blur(12px)',
        borderBottom: '1px solid #e5e7eb',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '14px 48px',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <LogoMark size={34} />
          <span style={{ fontWeight: 700, fontSize: 16 }}>NeuroSeg</span>
        </div>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <button
            onClick={() => onNavigate('login')}
            style={{ background: 'transparent', border: '1.5px solid #d1d5db', borderRadius: 8, padding: '8px 20px', fontWeight: 500, fontSize: 14, cursor: 'pointer', color: '#374151' }}
          >
            Sign in
          </button>
          <button
            onClick={() => onNavigate('register')}
            style={{ background: acc, border: 'none', borderRadius: 8, padding: '8px 20px', fontWeight: 600, fontSize: 14, cursor: 'pointer', color: '#fff' }}
          >
            Get started free
          </button>
        </div>
      </nav>

      {/* ── HERO ── */}
      <section style={{
        background: 'linear-gradient(135deg, #f0f7ff 0%, #ffffff 50%, #f5f3ff 100%)',
        padding: '80px 48px 72px', textAlign: 'center',
      }}>
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: 6,
          background: accLight, color: acc,
          borderRadius: 20, padding: '5px 14px', fontSize: 12.5, fontWeight: 600,
          marginBottom: 24, letterSpacing: '0.03em',
        }}>
          <IconBrain w={13} h={13} c={acc} />
          AI-Powered Medical Imaging · University Project 2024
        </div>

        <h1 style={{
          fontSize: 'clamp(2rem, 5vw, 3.5rem)', fontWeight: 700,
          lineHeight: 1.15, maxWidth: 720, margin: '0 auto 20px',
        }}>
          Brain Tumour Detection<br />
          <span style={{ color: acc }}>with Deep Learning</span>
        </h1>

        <p style={{ fontSize: 17, color: '#4b5563', maxWidth: 560, margin: '0 auto 36px', lineHeight: 1.7 }}>
          Upload an MRI scan and receive an instant AI-powered classification of tumour type,
          confidence scores, and clinical notes — all running locally on your machine.
        </p>

        <div style={{ display: 'flex', gap: 14, justifyContent: 'center', flexWrap: 'wrap' }}>
          <button
            onClick={() => onNavigate('register')}
            style={{ background: acc, color: '#fff', border: 'none', borderRadius: 10, padding: '13px 28px', fontWeight: 600, fontSize: 15.5, cursor: 'pointer', boxShadow: '0 4px 14px rgba(26,86,219,0.3)', display: 'flex', alignItems: 'center', gap: 8 }}
          >
            <IconUploadCloud w={18} h={18} c="#fff" />
            Start analysing free
          </button>
          <button
            onClick={() => onNavigate('login')}
            style={{ background: '#fff', color: '#374151', border: '1.5px solid #d1d5db', borderRadius: 10, padding: '13px 28px', fontWeight: 500, fontSize: 15.5, cursor: 'pointer' }}
          >
            Sign in
          </button>
        </div>

        {/* Stats */}
        <div style={{ display: 'flex', gap: 48, justifyContent: 'center', marginTop: 56, flexWrap: 'wrap' }}>
          {[
            ['4',     'Tumour classes'],
            ['< 2s',  'Analysis time'],
            ['95%+',  'Target accuracy'],
            ['100%',  'Local processing'],
          ].map(([val, label]) => (
            <div key={label} style={{ textAlign: 'center' }}>
              <div style={{ fontSize: 26, fontWeight: 700, color: acc }}>{val}</div>
              <div style={{ fontSize: 12.5, color: '#9ca3af', marginTop: 3 }}>{label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── FEATURES ── */}
      <section style={{ padding: '72px 48px', background: '#f9fafb' }}>
        <div style={{ maxWidth: 1040, margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: 48 }}>
            <h2 style={{ fontSize: 28, fontWeight: 700, marginBottom: 10 }}>Everything you need</h2>
            <p style={{ color: '#6b7280', fontSize: 15 }}>Built for researchers, students, and educators</p>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 18 }}>
            <Feature Icon={IconBrain}     title="Tumour Classification" desc="Classify MRI scans into glioma, meningioma, pituitary tumour, or no tumour using MobileNetV2." />
            <Feature Icon={IconLayers}    title="Segmentation"          desc="U-Net model trained on BraTS 2023 localises tumour regions within the scan." />
            <Feature Icon={IconZap}       title="Instant results"        desc="Get predictions with full confidence scores and class probability breakdown in seconds." />
            <Feature Icon={IconClipboard} title="Patient records"        desc="All analyses are saved locally so you can review and compare scans at any time." />
            <Feature Icon={IconShield}    title="Fully local"            desc="Images are processed on your machine. Nothing is sent to external servers." />
            <Feature Icon={IconFileDown}  title="Downloadable reports"   desc="Export results as structured JSON or HTML reports for documentation." />
          </div>
        </div>
      </section>

      {/* ── HOW IT WORKS ── */}
      <section style={{ padding: '72px 48px', background: '#fff' }}>
        <div style={{ maxWidth: 900, margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: 56 }}>
            <h2 style={{ fontSize: 28, fontWeight: 700, marginBottom: 10 }}>How it works</h2>
            <p style={{ color: '#6b7280', fontSize: 15 }}>Four simple steps from scan to result</p>
          </div>

          {/* Connector line behind steps */}
          <div style={{ position: 'relative' }}>
            <div style={{
              position: 'absolute', top: 28, left: '12.5%', right: '12.5%',
              height: 2, background: '#e5e7eb', zIndex: 0,
            }} />
            <div style={{ display: 'flex', gap: 0, alignItems: 'flex-start', position: 'relative', zIndex: 1 }}>
              <Step num="1" Icon={IconUploadCloud} title="Upload MRI"   desc="Drag and drop your MRI scan (JPG or PNG) into the upload panel." />
              <Step num="2" Icon={IconCpu}          title="Preprocess"   desc="Optional CLAHE enhancement and noise removal prepare the image." />
              <Step num="3" Icon={IconBrain}        title="AI analysis"  desc="MobileNetV2 classifies the scan across four tumour categories." />
              <Step num="4" Icon={IconActivity}     title="View results" desc="Confidence scores, severity rating, and recommendation are displayed." />
            </div>
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section style={{ background: acc, padding: '64px 48px', textAlign: 'center' }}>
        <h2 style={{ fontSize: 28, fontWeight: 700, color: '#fff', marginBottom: 12 }}>Ready to get started?</h2>
        <p style={{ color: 'rgba(255,255,255,0.8)', fontSize: 15, marginBottom: 28 }}>
          Create your free account and run your first analysis today.
        </p>
        <button
          onClick={() => onNavigate('register')}
          style={{ background: '#fff', color: acc, border: 'none', borderRadius: 10, padding: '13px 32px', fontWeight: 700, fontSize: 15.5, cursor: 'pointer', boxShadow: '0 4px 14px rgba(0,0,0,0.15)', display: 'inline-flex', alignItems: 'center', gap: 8 }}
        >
          <IconUploadCloud w={18} h={18} c={acc} />
          Create free account
        </button>
        <p style={{ color: 'rgba(255,255,255,0.6)', fontSize: 12.5, marginTop: 14 }}>
          No credit card required · For educational use only
        </p>
      </section>

      {/* ── FOOTER ── */}
      <footer style={{ background: '#111827', padding: '32px 48px', textAlign: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10, marginBottom: 10 }}>
          <LogoMark size={28} />
          <span style={{ fontWeight: 700, fontSize: 15, color: '#fff' }}>NeuroSeg</span>
        </div>
        <p style={{ color: '#9ca3af', fontSize: 13, marginBottom: 6 }}>
          AI-powered brain tumour detection · University Final-Year Project 2024
        </p>
        <p style={{ color: '#6b7280', fontSize: 12 }}>
          For educational purposes only · Not a certified medical device ·{' '}
          <button onClick={() => onNavigate('login')}    style={{ background: 'none', border: 'none', color: '#6b7280', cursor: 'pointer', fontSize: 12, textDecoration: 'underline' }}>Sign in</button>
          {' · '}
          <button onClick={() => onNavigate('register')} style={{ background: 'none', border: 'none', color: '#6b7280', cursor: 'pointer', fontSize: 12, textDecoration: 'underline' }}>Register</button>
        </p>
      </footer>
    </div>
  )
}
