import { Component, useEffect, useState } from 'react'
import Button from './Button'
import api from '../../services/api'

import { message } from '../../utils/message'

export function Busy() {
  return <p className="busy" role="status">Loadingâ€¦</p>
}

export function Form({ children, save, action }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function submit(event) {
    event.preventDefault()
    const form = event.currentTarget
    setBusy(true)
    setError('')
    try {
      await save(Object.fromEntries(new FormData(form)), form)
    } catch (err) {
      setError(message(err))
    } finally {
      setBusy(false)
    }
  }
  return <form onSubmit={submit} className="stack">
    {children}
    {error && <p role="alert">{error}</p>}
    <Button type="submit" disabled={busy}>{busy ? 'Workingâ€¦' : action}</Button>
  </form>
}

export function Resource({ path, children }) {
  const [state, setState] = useState({})
  useEffect(() => {
    const controller = new AbortController()
    api.get(path, { signal: controller.signal })
      .then(({ data }) => setState({ data, path }))
      .catch(err => { if (!controller.signal.aborted) setState({ error: message(err), path }) })
    return () => controller.abort()
  }, [path])
  if (state.path !== path) return <Busy />
  if (state.error) return <p role="alert">{state.error} <button onClick={() => location.reload()}>Retry</button></p>
  return children(state.data)
}

export class Boundary extends Component {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  render() {
    return this.state.failed ? <p role="alert">Could not display this page. <a href="/">Go home</a></p> : this.props.children
  }
}
