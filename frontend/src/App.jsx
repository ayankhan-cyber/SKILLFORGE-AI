import { useEffect, useRef, useState } from 'react'
import { api } from './api.js'
import Challenge from './Challenge.jsx'

const SAMPLE = `Programming in Python - Semester 2
Unit 1: Variables, conditional statements and loops
Unit 2: Strings and text processing
Unit 3: Lists, tuples and dictionaries
Unit 4: Functions, scope and recursion
Unit 5: Exception handling and file operations
Unit 6: Classes, objects and inheritance`

const STEPS = [['start', 'Syllabus'], ['topics', 'Topics'], ['quiz', 'Skill check'], ['project', 'Projects'], ['done', 'Results']]

export default function App() {
  const [session, setSession] = useState(null)
  const [health, setHealth] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const refreshHealth = () => api.health().then(setHealth).catch(() => {})

  useEffect(() => {
    refreshHealth()
    const id = localStorage.getItem('skillforge-session')
    if (!id) {
      setLoading(false)
      return
    }
    api.load(id).then(setSession)
      .catch((e) => (e.status === 404 ? localStorage.removeItem('skillforge-session') : setError(e.message)))
      .finally(() => setLoading(false))
  }, [])

  async function run(work) {
    setBusy(true)
    setError('')
    try {
      const next = await work()
      setSession(next)
      localStorage.setItem('skillforge-session', next.id)
      refreshHealth()
      return next
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  const act = (action, body) => run(() => api.act(session.id, action, body))

  function restart() {
    if (!window.confirm('Start again with a new syllabus? You will leave your current progress.')) return
    localStorage.removeItem('skillforge-session')
    setSession(null)
    setError('')
  }

  const stage = session?.stage ?? 'start'
  const at = STEPS.findIndex(([id]) => id === stage)

  return (
    <>
      <header className="top">
        <div className="brand"><Logo /> SkillForge AI</div>
        <ol className="steps" aria-label="Progress">
          {STEPS.map(([id, label], i) => (
            <li key={id} className={i < at ? 'past' : i === at ? 'now' : ''} aria-current={i === at ? 'step' : undefined}>{label}</li>
          ))}
        </ol>
        {session && <button className="quiet" onClick={restart}>New syllabus</button>}
      </header>
      <main>
        {error && <p className="alert" role="alert">{error}</p>}
        {loading ? <p className="muted">Loading your progress…</p>
          : stage === 'start' ? <Start busy={busy} health={health} onCreate={(f, t) => run(() => api.create(f, t))} />
          : stage === 'topics' ? <Topics key={session.id} session={session} busy={busy} act={act} />
          : stage === 'quiz' ? <Quiz key={session.id} session={session} busy={busy} act={act} />
          : stage === 'project' ? <Challenge key={session.current.topic + session.skills.map((s) => s.attempts)} session={session} busy={busy} act={act} />
          : <Results session={session} />}
      </main>
      {health && (
        <footer>
          {!health.ai ? 'Built-in mode: no AI key is set, so hints and explanation checks use simple rules.'
            : health.ai_error ? `${health.ai_error}. Built-in rules were used instead.`
            : `AI mentor: ${health.model}`}
        </footer>
      )}
    </>
  )
}

function Logo() {
  return (
    <svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true">
      <rect width="32" height="32" rx="7" fill="#f2a83b" />
      <path d="M8 20h16l-3 4H11zM8 12h13l4 4H12z" fill="#0f3d2e" />
    </svg>
  )
}

function Start({ busy, health, onCreate }) {
  const [text, setText] = useState('')
  const picker = useRef(null)
  return (
    <div className="narrow">
      <h1>Turn your syllabus into skills you can prove</h1>
      <p className="lead">Add your Python syllabus. SkillForge finds what you are weak at, gives you a project for it, then checks that you really understand the code you wrote.</p>
      <section className="card">
        <label htmlFor="syllabus">Syllabus text</label>
        <textarea id="syllabus" rows="8" value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste your units and topics here" />
        <div className="row">
          <button className="primary" disabled={busy || text.trim().length < 20} onClick={() => onCreate(null, text)}>
            {busy ? 'Reading syllabus…' : 'Find my topics'}
          </button>
          <button disabled={busy} onClick={() => picker.current.click()}>Upload a PDF</button>
          <button className="quiet" disabled={busy} onClick={() => setText(SAMPLE)}>Use a sample</button>
          <input ref={picker} type="file" accept=".pdf,.txt,.md" hidden aria-label="Syllabus file"
            onChange={(e) => { const f = e.target.files[0]; e.target.value = ''; if (f) onCreate(f) }} />
        </div>
        <p className="muted small">PDF or text file, up to 5 MB.{health?.ai && ' Your syllabus, code and answers are sent to Google Gemini. On the free plan Google may use them to improve its products, so leave out personal details.'}</p>
      </section>
    </div>
  )
}

function Topics({ session, busy, act }) {
  const [chosen, setChosen] = useState(() => session.topics.filter((t) => t.evidence).map((t) => t.id))
  const none = !session.topics.some((t) => t.evidence)
  const toggle = (id) => setChosen((c) => (c.includes(id) ? c.filter((x) => x !== id) : [...c, id]))
  return (
    <div className="narrow">
      <h1>{none ? 'No supported topics were found' : 'Check the topics we found'}</h1>
      <p className="lead">{none ? 'This prototype covers Python programming only. You can still choose topics below to try it.' : 'Remove anything your course does not cover, or add what we missed.'}</p>
      <div className="stack">
        {session.topics.map((t) => (
          <label key={t.id} className={`choice ${chosen.includes(t.id) ? 'on' : ''}`}>
            <input type="checkbox" checked={chosen.includes(t.id)} onChange={() => toggle(t.id)} />
            <span><strong>{t.name}</strong>
              <span className="muted small">{t.evidence ? `Found in your syllabus: ${t.evidence.join(', ') || 'matched by meaning'}` : 'Not found in your syllabus'}</span></span>
          </label>
        ))}
      </div>
      {session.other.length > 0 && <p className="muted small">Also in your syllabus, but not covered yet: {session.other.join(', ')}.</p>}
      <button className="primary" disabled={busy || !chosen.length} onClick={() => act('topics', { topics: chosen })}>
        Start skill check ({chosen.length * 2} questions)
      </button>
    </div>
  )
}

function Quiz({ session, busy, act }) {
  const [answers, setAnswers] = useState(() => session.quiz.map(() => null))
  const left = answers.filter((a) => a === null).length
  return (
    <div className="narrow">
      <h1>What do you know already?</h1>
      <p className="lead">Answer honestly. Your weakest topic becomes your first project.</p>
      {session.quiz.map((item, i) => (
        <fieldset key={i} className="card">
          <legend><span className="muted small">{item.topic}</span></legend>
          <p className="question">{item.q}</p>
          <div className="options">
            {item.options.map((option, o) => (
              <label key={o} className={`choice ${answers[i] === o ? 'on' : ''}`}>
                <input type="radio" name={`q${i}`} checked={answers[i] === o} onChange={() => setAnswers(answers.map((a, n) => (n === i ? o : a)))} />
                <code>{option}</code>
              </label>
            ))}
          </div>
        </fieldset>
      ))}
      <button className="primary" disabled={busy || left > 0} onClick={() => act('quiz', { answers })}>
        {left ? `${left} left to answer` : 'See my first project'}
      </button>
    </div>
  )
}

export function SkillList({ skills, activeId }) {
  return (
    <ul className="skills">
      {skills.map((s) => (
        <li key={s.id} className={s.id === activeId ? 'active' : ''}>
          <span>{s.name}</span>
          <span className={`tag ${s.verified ? 'good' : ''}`}>
            {s.verified ? `Verified ${s.score}` : s.id === activeId ? 'In progress' : s.attempts ? 'Try again later' : `Quiz ${s.quiz}%`}
          </span>
        </li>
      ))}
    </ul>
  )
}

function Results({ session }) {
  return (
    <div className="narrow">
      <h1>Every skill is verified</h1>
      <p className="lead">You built, changed, debugged and explained a project for each topic you chose in {session.subject}.</p>
      <div className="table"><table>
        <thead><tr><th>Skill</th><th>Quiz at start</th><th>Final score</th><th>Hints used</th><th>Explanation checked by</th></tr></thead>
        <tbody>
          {session.skills.map((s) => (
            <tr key={s.id}><td><strong>{s.name}</strong><br /><span className="muted small">{s.project}</span></td>
              <td>{s.quiz}%</td><td>{s.score} / 100</td><td>{s.hints}</td><td>{s.explained_by === 'gemini' ? 'Gemini' : 'Keyword check'}</td></tr>
          ))}
        </tbody>
      </table></div>
      <button className="primary" onClick={() => window.print()}>Print or save as PDF</button>
    </div>
  )
}
