window.ScamMindAPI = {
  async request(path, options = {}, token = '') {
    const controller = new AbortController();
    const deadline = setTimeout(() => controller.abort(), options.method ? 125000 : 20000);
    try {
      const response = await fetch(path, {
        ...options, signal: options.signal
          ? AbortSignal.any([controller.signal, options.signal]) : controller.signal,
        headers: {
          ...(options.body ? {'Content-Type': 'application/json', Prefer: 'respond-async'} : {}),
          ...(token ? {Authorization: 'Bearer ' + token} : {}),
          ...options.headers
        }
      });
      if (response.status === 204) return null;
      if (response.ok) {
        const value = await response.json();
        if (response.status === 202 && value.status === 'running' && value.status_url) {
          const job = await this.waitForTurn(value.status_url, token, controller.signal);
          if (job.status !== 'complete') throw new Error('Turn status unavailable');
          return job.result;
        }
        return value;
      }
      const error = new Error('API request failed');
      error.status = response.status;
      try { error.code = (await response.json()).error; } catch { /* Status remains usable. */ }
      const retryAfter = Number(response.headers.get('Retry-After'));
      if (Number.isFinite(retryAfter) && retryAfter > 0) error.retryAfter = Math.ceil(retryAfter);
      throw error;
    } finally {
      clearTimeout(deadline);
    }
  },
  async waitForTurn(path, token, signal) {
    if (!/^\/v1\/sessions\/[a-f0-9-]+\/requests\/[\w-]+$/i.test(path)) throw new Error('Invalid status path');
    const overallDeadline = Date.now() + 125000;
    const streaming = new AbortController();
    const timer = setTimeout(() => streaming.abort(), 110000);
    try {
      const response = await fetch(path, {
        headers: {Accept: 'text/event-stream', Authorization: 'Bearer ' + token},
        signal: signal ? AbortSignal.any([signal, streaming.signal]) : streaming.signal
      });
      if (!response.ok) {
        const error = new Error('Status unavailable'); error.status = response.status; throw error;
      }
      if (response.headers.get('Content-Type')?.includes('text/event-stream')) {
        const reader = response.body.getReader(), decoder = new TextDecoder();
        let buffer = '';
        try {
          while (true) {
            const {value, done} = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, {stream: true}).replace(/\r\n/g, '\n');
            let end;
            while ((end = buffer.indexOf('\n\n')) >= 0) {
              const event = buffer.slice(0, end); buffer = buffer.slice(end + 2);
              const data = event.split('\n').filter(line => line.startsWith('data:')).map(line => line.slice(5).trim()).join('\n');
              if (!data) continue;
              const payload = JSON.parse(data);
              if (event.includes('event: text')) window.dispatchEvent(new CustomEvent('scammind-text', {detail: {path, text: payload.text}}));
              if (event.includes('event: done')) {
                this.trackPersistence(path, token, payload);
                return payload;
              }
            }
          }
        } finally { await reader.cancel().catch(() => {}); }
      } else {
        const status = await response.json();
        if (status.status !== 'running') { this.trackPersistence(path, token, status); return status; }
      }
    } catch (error) {
      if (signal?.aborted || error.status && error.status < 500) throw error;
    } finally { clearTimeout(timer); }
    // A disconnected status stream can be recovered with read-only polling.
    const deadline = overallDeadline;
    while (Date.now() < deadline) {
      if (signal?.aborted) throw new DOMException('Request timed out', 'AbortError');
      const status = await this.request(path, {signal}, token);
      if (status.status !== 'running') {
        this.trackPersistence(path, token, status);
        return status;
      }
      await new Promise(resolve => setTimeout(resolve, 400));
    }
    throw new DOMException('Request timed out', 'AbortError');
  },
  trackPersistence(path, token, status) {
    if (status.persistence === 'pending') void this.followPersistence(path, token);
    if (status.persistence === 'failed') this.persistenceFailure();
  },
  async followPersistence(path, token) {
    const deadline = Date.now() + 30000;
    try {
      while (Date.now() < deadline) {
        await new Promise(resolve => setTimeout(resolve, 750));
        const status = await this.request(path, {}, token);
        if (status.persistence === 'saved' || status.status === 'not_found'
            || status.status === 'complete' && status.persistence === undefined) return;
        if (status.persistence === 'failed') { this.persistenceFailure(); return; }
      }
      this.persistenceFailure();
    } catch (error) { if (error.status !== 404) this.persistenceFailure(); }
  },
  persistenceFailure() {
    window.dispatchEvent(new Event('scammind-persistence-failed'));
  }
};
