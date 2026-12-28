import { useEffect, useRef, useState } from 'react'
import { SkillList } from './App.jsx'

const STAGES = [['build', 'Build'], ['modify', 'Change'], ['debug', 'Debug'], ['explain', 'Explain']]
const HEADINGS = { build: 'Requirements', modify: 'Change request', debug: 'Find the bug', explain: 'Explain your code' }
const INTRO = {
  modify: 'Your code works. Now the requirements change, so you need to understand it well enough to change it.',
  debug: 'Here is someone else’s broken code on the same topic.',
  explain: 'Last step. Answer in your own words.',
}

export default function Challenge({ session, busy, act }) {
  const c = session.current
  const done = c.stage === 'complete'
  const saved = c.stage === 'explain' ? c.explanation : c.code[c.stage] ?? ''
  const [draft, setDraft] = useState(saved)
  const [question, setQuestion] = useState('')
  const [doing, setDoing] = useState('')
  const heading = useRef(null)
  const first = useRef(true)

  useEffect(() => {
    if (first.current) {
      first.current = false
      return
    }
    setDraft(saved)
    heading.current?.focus()
  }, [c.stage])

  async function go(name, action, body) {
    setDoing(name)
    const next = await act(action, body)
    setDoing('')
    return next
  }
  const submit = () => go('submit', 'submit', { stage: c.stage, answer: draft })
  async function ask(e) {
    e.preventDefault()
    if (await go('hint', 'hint', { question, code: draft })) setQuestion('')
  }
  function leave() {
    if (window.confirm('Leave this challenge? It will not be verified, and you can try it again later.')) go('next', 'next')
  }

  const result = c.result?.stage === c.stage ? c.result : null
  const justPassed = c.result?.passed && !result && !done
  const skill = session.skills.find((s) => s.id === c.topic)

  return (
    <div className="workspace">
      <div>
        <p className="muted small">{c.topic_name}</p>
        <h1>{c.title}</h1>
        <p className="lead">{c.tasks.build}</p>
        <ol className="stages">
          {STAGES.map(([id, label]) => (
            <li key={id} className={c.passed.includes(id) ? 'past' : id === c.stage ? 'now' : ''}>
              {label}<span className="muted small"> {session.weights[id]} pts</span></li>
          ))}
        </ol>

        {done ? (
          <section className="card pass">
            <h2 ref={heading} tabIndex="-1">Skill verified: {skill.score} / 100</h2>
            <p>You built it, changed it, fixed a bug and explained it.</p>
            <Explained result={c.result} />
            <button className="primary" disabled={busy} onClick={() => go('next', 'next')}>
              {session.skills.every((s) => s.verified) ? 'See my results' : 'Next project'}</button>
          </section>
        ) : (
          <section>
            {justPassed && <p className="notice" role="status">All checks passed.</p>}
            <h2 ref={heading} tabIndex="-1">{HEADINGS[c.stage]}</h2>
            {INTRO[c.stage] && <p className="muted">{INTRO[c.stage]}</p>}
            {c.stage === 'build' ? <ul className="reqs">{c.requirements.map((r) => <li key={r}>{r}</li>)}</ul>
              : <p className="task">{c.tasks[c.stage]}</p>}
            {c.stage === 'explain' ? (
              <>
                <details><summary>Show my code</summary><pre>{c.code.modify}</pre></details>
                <label htmlFor="answer">Your explanation</label>
                <textarea id="answer" rows="7" maxLength="4000" value={draft} onChange={(e) => setDraft(e.target.value)} />
              </>
            ) : <Editor key={c.stage} value={draft} onChange={setDraft} />}
            <div className="row">
              <button className="primary" disabled={busy || !draft.trim()} onClick={submit}>
                {doing === 'submit' ? 'Checking…' : c.stage === 'explain' ? 'Check my explanation' : 'Run checks'}</button>
              <button className="quiet" disabled={busy} onClick={leave}>Leave this challenge</button>
            </div>
            <div aria-live="polite">{result && (c.stage === 'explain' ? <Explained result={result} /> : <Tests result={result} />)}</div>
          </section>
        )}
      </div>

      <aside>
        <section className="card">
          <h2>Why this project</h2>
          <p>{c.why}</p>
        </section>
        {!done && (
          <section className="card">
            <h2>Mentor</h2>
            <p className="muted small">Gives hints, never the full answer.</p>
            {c.chat.map((m, i) => (
              <div key={i} className="chat">
                {m.question && <p className="asked">{m.question}</p>}
                <p>{m.hint}</p>
                <span className="muted small">{m.source === 'gemini' ? 'Gemini' : 'Built-in hint'}</span>
              </div>
            ))}
            <form onSubmit={ask}>
              <label htmlFor="ask">Ask a question (optional)</label>
              <input id="ask" value={question} maxLength="500" onChange={(e) => setQuestion(e.target.value)} />
              <button disabled={busy}>{doing === 'hint' ? 'Thinking…' : 'Get a hint'}</button>
            </form>
          </section>
        )}
        <section className="card">
          <h2>Your roadmap</h2>
          <SkillList skills={session.skills} activeId={done ? null : c.topic} />
        </section>
      </aside>
    </div>
  )
}

function Tests({ result }) {
  return (
    <div className="results">
      {result.error && <p className="alert">{result.error}</p>}
      <ul>{result.tests.map((t) => (
        <li key={t.name} className={t.passed ? 'ok' : 'no'}>
          <strong>{t.passed ? 'Passed' : 'Not yet'}</strong> {t.name}
          {t.detail && <code>{t.detail}</code>}
        </li>))}</ul>
      {result.stdout && <><p className="muted small">Your printed output</p><pre>{result.stdout}</pre></>}
    </div>
  )
}

function Explained({ result }) {
  if (!result?.points) return null
  return (
    <div className="results">
      <ul>{result.points.map((p) => (
        <li key={p.point} className={p.met ? 'ok' : 'no'}>
          <strong>{p.met ? 'Clear' : 'Missing'}</strong> {result.passed || p.met ? p.point : 'One idea is not clear yet'}</li>))}</ul>
      {result.feedback && <p>{result.feedback}</p>}
    </div>
  )
}

function Editor({ value, onChange }) {
  const box = useRef(null)
  const caret = useRef(null)
  useEffect(() => {
    if (caret.current !== null) {
      box.current.setSelectionRange(caret.current, caret.current)
      caret.current = null
    }
  }, [value])

  function insert(text) {
    const { selectionStart: a, selectionEnd: b } = box.current
    caret.current = a + text.length
    onChange(value.slice(0, a) + text + value.slice(b))
  }
  function keys(e) {
    if (e.key === 'Tab' && !e.shiftKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault()
      insert('    ')
    } else if (e.key === 'Enter' && !e.ctrlKey) {
      e.preventDefault()
      const line = value.slice(0, box.current.selectionStart).split('\n').pop()
      insert('\n' + line.match(/^ */)[0] + (line.trimEnd().endsWith(':') ? '    ' : ''))
    } else if (e.key === 'Escape') {
      box.current.blur()
    }
  }
  return (
    <>
      <label htmlFor="code">Your Python code</label>
      <textarea id="code" className="code" ref={box} value={value} spellCheck="false" autoCapitalize="off" autoCorrect="off"
        rows={Math.min(26, Math.max(12, value.split('\n').length + 2))} maxLength="20000"
        onChange={(e) => onChange(e.target.value)} onKeyDown={keys} />
      <p className="muted small">Tab adds spaces. Press Esc to leave the editor.</p>
    </>
  )
}
