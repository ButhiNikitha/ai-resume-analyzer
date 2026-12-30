import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { UploadCloud } from 'lucide-react'
import { Form, Resource } from '../components/common/Async'
import api from '../services/api'

const limit = Math.min(5, Number(import.meta.env.VITE_MAX_UPLOAD_SIZE_MB) || 5)

export function Upload() {
  const [file, choose] = useState(null)
  const [progress, report] = useState(null)
  const navigate = useNavigate()
  const invalid = file && (!/\.(pdf|docx)$/i.test(file.name) || !file.size || file.size > limit * 1048576)
  async function upload() {
    if (!file || invalid) throw new Error('Choose a valid resume first.')
    const body = new FormData()
    body.append('file', file)
    try {
      report(0)
      const { data } = await api.post('/resumes', body, {
        onUploadProgress: e => report(Math.round((e.progress || 0) * 100))
      })
      navigate('/job/' + data.id)
    } finally { report(null) }
  }
  return <>
    <h1>Upload your resume</h1>
    <p>We keep extracted details for analysis. You can delete the resume and its reports from History.</p>
    <Form save={upload} action="Continue to job details">
      <label className="drop" onDragOver={e => e.preventDefault()} onDrop={e => {
        e.preventDefault()
        choose(e.dataTransfer.files[0])
      }}>
        <UploadCloud size={38} /> Drop a PDF or DOCX here or browse · {limit} MB maximum
        <input type="file" accept=".pdf,.docx" onChange={e => choose(e.target.files[0])} />
      </label>
      {file && <span>{file.name} · {(file.size / 1024).toFixed(1)} KB</span>}
      {invalid && <span role="alert">Choose a nonempty PDF or DOCX within the size limit.</span>}
      {progress !== null && <progress aria-label="Upload progress" max="100" value={progress} />}
    </Form>
  </>
}

export function Job() {
  const { id } = useParams()
  const navigate = useNavigate()
  async function analyze(fields) {
    if (!fields.title.trim() || !fields.description.trim()) throw new Error('Enter a title and description.')
    const { data } = await api.post('/analyses', { ...fields, resume_id: Number(id) })
    navigate('/results/' + data.id)
  }
  return <>
    <h1>Compare with a job</h1>
    <Resource path={'/resumes/' + id}>{resume => <details open>
      <summary>Extracted from {resume.filename}</summary>
      <p>{resume.skills.join(', ') || 'No recognized skills'}</p>
      {Object.entries(resume.info).map(([key, value]) => <p key={key}><b>{key}</b> {value}</p>)}
    </details>}</Resource>
    <Form action="Analyze resume" save={analyze}>
      <label>Job title<input name="title" required maxLength={150} /></label>
      <label>Company (optional)<input name="company" maxLength={150} /></label>
      <label>Job description<textarea name="description" rows={8} required maxLength={20000} /></label>
      <p>Optional details from the posting. Separate skills with commas.</p>
      {['Required skills','Preferred skills','Qualifications','Experience'].map(label =>
        <label key={label}>{label}<input name={label.split(' ')[0].toLowerCase()} maxLength={500} /></label>)}
    </Form>
  </>
}
