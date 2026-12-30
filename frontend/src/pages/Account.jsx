import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Form } from '../components/common/Async'
import { useAuth } from '../context/session'
import api from '../services/api'

function Password({ name = 'password', label = 'Password', current = false }) {
  const [visible, show] = useState(false)
  return <div className="password">
    <label>{label}<input type={visible ? 'text' : 'password'} name={name} required
      autoComplete={current ? 'current-password' : 'new-password'} minLength={current ? 1 : 12} maxLength={128} /></label>
    <button type="button" aria-pressed={visible} onClick={() => show(!visible)}>{visible ? 'Hide' : 'Show'}</button>
  </div>
}

function Name({ value }) {
  return <label>Full name<input name="name" autoComplete="name" required pattern=".*\S.*" maxLength={100} defaultValue={value} /></label>
}

export function Account({ register }) {
  const { setUser } = useAuth()
  const navigate = useNavigate()
  const title = register ? 'Create account' : 'Log in'
  async function save({ confirm, ...fields }) {
    if (register && confirm !== fields.password) throw new Error('Passwords must match.')
    const { data } = await api.post(register ? '/register' : '/login', fields)
    setUser(data)
    navigate('/dashboard', { replace: true })
  }
  return <section className="account panel">
    <h1>{title}</h1>
    <Form action={title} save={save}>
      {register && <Name />}
      <label>Email<input type="email" name="email" autoComplete="email" required maxLength={254} /></label>
      <Password current={!register} />
      {register && <><small>Use at least 12 characters.</small><Password label="Confirm password" name="confirm" /></>}
    </Form>
    <Link to={register ? '/login' : '/register'}>{register ? 'Already registered? Log in' : 'Create an account'}</Link>
  </section>
}

export function Profile() {
  const { user, setUser } = useAuth()
  const [note, notify] = useState('')
  return <>
    <h1>Profile</h1>
    <p>{user.email}</p>
    <Form action="Save changes" save={async fields => {
      setUser((await api.patch('/profile', fields)).data)
      notify('Profile saved.')
    }}><Name value={user.name} /></Form>
    <h2>Change password</h2>
    <Form action="Update password" save={async (fields, form) => {
      await api.patch('/password', fields)
      form.reset()
      notify('Password changed. Other sessions signed out.')
    }}>
      <Password current name="current" label="Current password" />
      <Password label="New password (12 characters minimum)" />
    </Form>
    {note && <p role="status" className="toast">{note}</p>}
  </>
}
