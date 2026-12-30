import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ResponsiveContainer, LineChart, Line, YAxis, Tooltip, XAxis } from 'recharts'
import { message } from '../utils/message'
import { Resource } from '../components/common/Async'
import api from '../services/api'

const percent = value => value == null ? 'Unavailable' : Number(value.toFixed(1)) + '%'

function Records({ rows, history, resumes, reload }) {
  const [search, filter] = useState('')
  const [minimum, setMinimum] = useState(0)
  const [error, warn] = useState('')
  async function remove(path, question) {
    if (!window.confirm(question)) return
    try {
      await api.delete(path)
      reload()
    } catch (err) { warn(message(err)) }
  }
  const matches = rows.filter(row => row.score >= minimum &&
    (row.title + ' ' + row.company).toLowerCase().includes(search.toLowerCase()))
  return <>
    {history && <div className="row">
      <label>Search jobs<input type="search" value={search} onChange={e => filter(e.target.value)} /></label>
      <label>Minimum score<select onChange={e => setMinimum(Number(e.target.value))}>
        {[0, 50, 70, 90].map(n => <option key={n} value={n}>{n}%</option>)}
      </select></label>
    </div>}
    {error && <p role="alert">{error}</p>}
    {!matches.length && <p>No matching reports yet.</p>}
    {matches.map(row => <div className="row record" key={row.id}>
      <Link to={'/results/' + row.id}>{row.title} {row.company}</Link>
      <time>{new Date(row.date).toLocaleDateString()}</time>
      <b>{percent(row.score)}</b>
      {history && <button onClick={() => remove('/analyses/' + row.id, 'Delete this report and job description?')}>Delete report</button>}
    </div>)}
    {history && <>
      <h2>Saved resumes</h2>
      {!resumes.length && <p>No saved resumes.</p>}
      {resumes.map(r => <div className="row record" key={r.id}>
        <Link to={'/job/' + r.id}>{r.filename}</Link>
        <button onClick={() => remove('/resumes/' + r.id, 'Delete this resume and all its reports and jobs?')}>Delete resume</button>
      </div>)}
    </>}
  </>
}

export function Overview({ history = false }) {
  const [version, refresh] = useState(0)
  return <>
    <h1>{history ? 'Analysis history' : 'Dashboard'}</h1>
    <Link className="btn btn-primary" to="/upload">New analysis</Link>
    <Resource key={version} path="/analyses">{({ rows, resumes }) => <>
      {!history && <>
        <div className="stats">
          <div>Resumes analyzed<strong>{new Set(rows.map(r => r.resume_id)).size}</strong></div>
          <div>Latest match<strong>{percent(rows[0]?.score)}</strong></div>
          <div>Average match<strong>{percent(rows.length ? rows.reduce((n,r) => n + r.score,0) / rows.length : null)}</strong></div>
        </div>
        {rows.length > 0 && <>
          <h2>Match scores over time</h2>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={rows.slice(0,12).reverse()}>
              <XAxis dataKey="title" hide /><YAxis domain={[0,100]} unit="%" />
              <Tooltip /><Line dataKey="score" stroke="#2563eb" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </>}
        <h2>Recent analyses</h2>
      </>}
      <Records rows={history ? rows : rows.slice(0,5)} history={history} resumes={resumes} reload={() => refresh(version + 1)} />
    </>}</Resource>
  </>
}

export function Report({ advice }) {
  const { id } = useParams()
  return <Resource path={'/analyses/' + id}>{report => <>
    <h1>{report.title}</h1>
    <Link to={(advice ? '/results/' : '/recommendations/') + id}>{advice ? 'Back to results' : 'View recommendations'}</Link>
    {advice ? <>
      <h2>Learning roadmap</h2>
      <ol>{report.recommendations.map((r,i) => <li key={i}><p>{r.text}</p>
        {r.url && <a href={r.url} target="_blank" rel="noreferrer">Learning resources</a>}</li>)}</ol>
    </> : <>
      <h2>Compatibility {percent(report.score)}</h2>
      <p>Estimated alignment with this posting. Employers and screening tools may evaluate your application differently.</p>
      {Object.entries(report.scores).map(([name,value]) => <div key={name}>
        <p>{name} · {percent(value)}</p>
        {value != null && <meter min="0" max="100" value={value} aria-label={name} />}
      </div>)}
      <p>{report.explanation}</p>
      <details>
        <summary>How this comparison works</summary>
        <p>Required skill coverage counts exact matches after alias normalization. TF-IDF compares weighted word patterns using cosine similarity. Preferred and related skills receive no direct coverage credit.</p>
        <p>Skill recognition uses a limited dictionary. Check the results against the original posting.</p>
        {report.requirements?.qualifications && <p>Qualifications - {report.requirements.qualifications}</p>}
        {report.requirements?.experience && <p>Experience - {report.requirements.experience}</p>}
      </details>
      {Object.entries(report.groups).map(([name, items]) => <section key={name}>
        <h3>{name}</h3><p>{items.join(', ') || 'None identified'}</p>
      </section>)}
    </>}
  </>}</Resource>
}
