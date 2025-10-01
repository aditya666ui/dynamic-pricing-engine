import React, { useState } from 'react'
import axios from 'axios'

export default function App() {
  const [result, setResult] = useState(null)

  async function getPrice() {
    // Try to load the example request from the repo (available when serving the repo files)
    let payload = { customer: {}, items: [{ sku: 'W-001', qty: 1, options: { size: 'standard' } }] }
    try {
      const example = await fetch('/api/data/examples/price_request_example.json')
      if (example.ok) {
        payload = await example.json()
      }
    } catch (_) {
      // ignore and use inline payload
    }

    try {
      const r = await axios.post('/api/price', payload)
      setResult(r.data)
    } catch (e) {
      setResult({ error: e.toString() })
    }
  }

  return (
    <div style={{ padding: 24 }}>
      <h1>H2N Pricing Prototype</h1>
      <button onClick={getPrice}>Get Price</button>
      <pre>{JSON.stringify(result, null, 2)}</pre>
    </div>
  )
}
