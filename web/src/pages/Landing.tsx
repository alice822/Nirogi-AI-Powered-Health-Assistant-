import { Link } from 'react-router-dom'
import { useAuth } from '../auth'
import { Check, Docs, Eye, Lock, Logo, Mic, Question, Speaker, Upload } from '../icons'

const STEPS = [
  { n: 1, title: 'Upload your report', text: 'Add the PDF you got from your lab. Photos and scans are coming soon.' },
  { n: 2, title: 'See every result explained', text: 'Each test comes with a plain description, your lab’s own range, and the exact line it was read from.' },
  { n: 3, title: 'Go to your appointment prepared', text: 'Get questions to ask your doctor, or have the summary read aloud, slowly.' },
]

const FEATURES = [
  { icon: <Docs />, title: 'Plain-language explanations', live: true, text: 'What each test measures, in words anyone can follow. No medical background needed.' },
  { icon: <Check />, title: 'Your lab’s own ranges', live: true, text: 'Results are compared with the range printed on your report, never with one we made up.' },
  { icon: <Eye />, title: 'Always shows its source', live: true, text: 'Every result links back to the line it was read from, so you can check it.' },
  { icon: <Question />, title: 'Questions for your doctor', live: true, text: 'A short list of questions built from your results, ready for your next visit.' },
  { icon: <Speaker />, title: 'Read aloud, slowly', live: true, text: 'Have your summary spoken at an easy pace. Helpful for anyone who finds reading hard.' },
  { icon: <Lock />, title: 'A private history', live: true, text: 'Save reports to your account, encrypted. Export or delete them whenever you like.' },
  { icon: <Mic />, title: 'Ask by voice', live: false, text: 'Speak your question about a report and hear a clear answer.' },
  { icon: <Upload />, title: 'Photos and scans', live: false, text: 'Take a picture of a paper report instead of finding a PDF.' },
  { icon: <Docs />, title: 'Family support', live: false, text: 'Help a parent understand their reports, with their permission.' },
]

const FAQ = [
  { q: 'Does Nirogi diagnose me?', a: 'No. Nirogi explains what a test measures and tells you whether a result is inside or outside the range your lab printed. It never diagnoses a condition, recommends treatment, or tells you to change or stop a medicine. Only your doctor can tell you what a result means for you.' },
  { q: 'Which reports does it work with?', a: 'Right now, lab reports in PDF form that print a reference range next to each result. Layouts vary a lot between labs, so if Nirogi cannot read a line safely, it says so and asks you to check that line with your lab. It does not guess.' },
  { q: 'Who can see my reports?', a: 'Uploads are read in memory and the file itself is not stored. If you choose to save a report, only the extracted results are kept, tied to your account and encrypted in our database. You can export or delete everything from Settings at any time.' },
  { q: 'Have doctors checked the explanations?', a: 'Not yet. The plain-language test descriptions are a draft and have not been reviewed by a clinician. We will say so here once they have been. Until then, treat them as general information.' },
  { q: 'What does it cost?', a: 'Nirogi is in early access and free to try. Pricing has not been decided.' },
]

export default function Landing() {
  const { user } = useAuth()
  return (
    <>
      <header className="site-header dark">
        <div className="wrap">
          <Link to="/" className="logo"><Logo color="#8ee0c8" />Nirogi</Link>
          <nav className="site-nav" aria-label="Site">
            <a href="#how">How it works</a>
            <a href="#features">Features</a>
            <a href="#safety">Safety &amp; privacy</a>
            <a href="#faq">FAQ</a>
          </nav>
          <div className="header-cta">
            {user ? (
              <Link to="/app" className="btn sun sm">Open workspace</Link>
            ) : (
              <>
                <Link to="/login" className="login">Log in</Link>
                <Link to="/signup" className="btn sun sm">Get started free</Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main>
        <section className="hero dark">
          <div className="wrap">
            <div>
              <p className="eyebrow">Your personal health companion</p>
              <h1>Understand your medical reports, <em>in plain language.</em></h1>
              <p className="lead">
                Upload a lab report and Nirogi explains each result in simple words, shows you exactly where it came
                from, and helps you prepare questions for your doctor.
              </p>
              <div className="actions">
                <Link to={user ? '/app' : '/signup'} className="btn sun">{user ? 'Open your workspace' : 'Get started free'}</Link>
                <a href="#how" className="btn ghost-light">See how it works</a>
              </div>
              <div className="trust">
                <span className="pill"><Check size={18} />Never diagnoses</span>
                <span className="pill"><Check size={18} />Uses your lab’s own ranges</span>
                <span className="pill"><Check size={18} />Delete your data any time</span>
              </div>
            </div>

            <div className="mock" role="img" aria-label="Example of a Nirogi report explanation, using sample data">
              <div className="mock-card" aria-hidden="true">
                <div className="mock-top"><strong>Blood test</strong><span className="mock-tag">Sample data</span></div>
                <div className="mock-row"><div><div className="n">Hemoglobin</div><div className="v">12.5 g/dL · lab range 12.0 to 15.5</div></div><span className="chip ok">In range</span></div>
                <div className="mock-row"><div><div className="n">RBC Count</div><div className="v">3.72 · lab range 4.00 to 5.20</div></div><span className="chip out">Below range</span></div>
                <div className="mock-explain">
                  Red blood cells carry oxygen around your body. This is below the range your lab printed. That is not a diagnosis. A good thing to ask your doctor about.
                </div>
              </div>
              <div className="mock-source" aria-hidden="true"><b>Read from your report</b>“RBC Count 3.72 10^12/L 4.00 - 5.20 L”</div>
            </div>
          </div>
        </section>

        <section className="section" id="how">
          <div className="wrap">
            <div className="section-head">
              <p className="eyebrow">How it works</p>
              <h2>From a confusing page of numbers to a clear conversation</h2>
              <p>Three steps. No medical knowledge required.</p>
            </div>
            <div className="steps">
              {STEPS.map((s) => (
                <div className="step" key={s.n}>
                  <div className="num">{s.n}</div>
                  <h3>{s.title}</h3>
                  <p>{s.text}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="section alt" id="features">
          <div className="wrap">
            <div className="section-head">
              <p className="eyebrow">Features</p>
              <h2>Built for people who just want to understand</h2>
              <p>What works today is marked <span className="chip live">Available</span>. What we are still building is marked <span className="chip soon">Coming soon</span>.</p>
            </div>
            <div className="features">
              {FEATURES.map((f) => (
                <div className="feature" key={f.title}>
                  <div className="ic">{f.icon}</div>
                  <h3>{f.title} <span className={f.live ? 'chip live' : 'chip soon'}>{f.live ? 'Available' : 'Coming soon'}</span></h3>
                  <p>{f.text}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="section" id="safety">
          <div className="wrap">
            <div className="section-head">
              <p className="eyebrow">Safety &amp; privacy</p>
              <h2>Explains. Never decides for you.</h2>
              <p>Health information is personal. Here is exactly where the lines are.</p>
            </div>
            <div className="two-col">
              <div className="panel dark">
                <h3>What Nirogi will never do</h3>
                <ul>
                  <li><Check size={20} />Diagnose a condition</li>
                  <li><Check size={20} />Prescribe, or tell you to change or stop a medicine</li>
                  <li><Check size={20} />Replace your doctor or an emergency service</li>
                  <li><Check size={20} />Guess a result it cannot read. It asks you to check with your lab instead</li>
                </ul>
                <p className="small" style={{ marginTop: 22, color: 'rgba(255,255,255,.75)' }}>
                  If you feel very unwell, call your local emergency number.
                </p>
              </div>
              <div className="panel">
                <h3>How your data is handled</h3>
                <ul>
                  <li><Lock size={20} />Your uploaded file is read in memory and is not stored</li>
                  <li><Lock size={20} />Reports you choose to save are encrypted in our database</li>
                  <li><Lock size={20} />Passwords are stored as one-way hashes, never as text</li>
                  <li><Lock size={20} />Export or permanently delete all of your data from Settings</li>
                </ul>
              </div>
            </div>
          </div>
        </section>

        <section className="section alt" id="faq">
          <div className="wrap">
            <div className="section-head">
              <p className="eyebrow">Questions</p>
              <h2>Straight answers</h2>
            </div>
            <div className="faq">
              {FAQ.map((f) => (
                <details key={f.q}><summary>{f.q}</summary><p>{f.a}</p></details>
              ))}
            </div>
          </div>
        </section>

        <section className="section">
          <div className="wrap">
            <div className="cta-band dark">
              <h2>Make your next report make sense</h2>
              <p>Free to try during early access. It takes less than a minute to start.</p>
              <Link to={user ? '/app' : '/signup'} className="btn sun">{user ? 'Open your workspace' : 'Get started free'}</Link>
            </div>
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <div className="wrap">
          <div className="top">
            <Link to="/" className="logo"><Logo color="#0f6b5c" />Nirogi</Link>
            <span>Early access</span>
          </div>
          <p>
            Nirogi provides general information to help you understand your own medical reports. It is not medical
            advice and does not diagnose or treat any condition. Always talk to a qualified healthcare professional
            about your results.
          </p>
        </div>
      </footer>
    </>
  )
}
