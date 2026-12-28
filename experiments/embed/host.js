'use strict';

// Task 003 host bridge. Runs only on http://127.0.0.1:8765 and talks to the
// Draw.io iframe only on exact origin http://127.0.0.1:8766.
//
// Protocol facts verified against pinned vendor/drawio/js/app.min.js (v32.8.3):
// - With proto=json, Draw.io posts JSON *strings* to (window.opener||window.parent)
//   using targetOrigin "*" (e.g. {"event":"init"}). Host therefore checks both
//   event.origin === VENDOR_ORIGIN and event.source === iframe.contentWindow.
// - Inbound postMessage to Draw.io must be a JSON string whose source is
//   window.parent (here) and whose origin passes isEmbedMessageOrigin (any
//   127.0.0.1 origin passes on Draw.io's side, so host-side checks are essential).
// - {action:"load", xml} loads XML and posts back {event:"load", xml, ...}.
// - {event:"save", xml} is posted by Draw.io's embed save override. Because we
//   pass keepmodified=1, Draw.io does NOT clear editor.modified itself.
//   Draw.io has no native save-ack event in proto=json: we send
//   {action:"status", message:"Saved", modified:false} ONLY after /api/save
//   returns HTTP 200 with {"ok":true}, and on failure send status with
//   modified:true so Draw.io stays marked modified.
// - Embed has no built-in ack that persists files: current file is EmbedFile, so
//   Draw.io's save override never calls saveFile().

(function () {
  const EXPECTED_HOST_ORIGIN = 'http://127.0.0.1:8765';
  const VENDOR_ORIGIN = 'http://127.0.0.1:8766';
  const IFRAME_PARAMS = new URLSearchParams({
    embed: '1',
    proto: 'json',
    keepmodified: '1',
    noExitBtn: '1',
    pwa: '0',
    plugins: '0',
    ui: 'kennedy',
  });
  // Note: 'pages' is intentionally omitted so "0" != urlParams.pages is true and
  // save returns a full <mxfile> document (getFileData(true)), not <mxGraphModel>.
  const IFRAME_URL =
    VENDOR_ORIGIN + '/vendor/drawio/index.html?' + IFRAME_PARAMS.toString();
  const TOKEN_HEADER = 'X-Task0-Token';
  const LOG_STORAGE_KEY = 'onboard.task003.messageLog.v1';
  const MAX_LOG_LINES = 2000;
  const MAX_LOG_CHARS = 2000000;

  const statusEl = document.getElementById('status');
  const endpointsEl = document.getElementById('endpoints');
  const logEl = document.getElementById('log');
  const logStatusEl = document.getElementById('log-status');
  const copyBtn = document.getElementById('copy-log');
  const clearBtn = document.getElementById('clear-log');
  const requestSaveBtn = document.getElementById('request-save');
  const iframe = document.getElementById('drawio-frame');

  endpointsEl.textContent =
    'Host origin: ' + EXPECTED_HOST_ORIGIN +
    ' | Vendor iframe origin: ' + VENDOR_ORIGIN +
    ' | Token is only in this page URL and X-Task0-Token header (never in iframe URL).';

  let lines = [];
  let nextSeq = 1;
  let loadStarted = false;
  let saveInFlight = false;

  function setStatus(text) {
    statusEl.textContent = text;
  }

  function renderLog() {
    logEl.textContent = lines.length ? lines.join('\n') + '\n' : '';
  }

  function persistLog() {
    try {
      sessionStorage.setItem(LOG_STORAGE_KEY, JSON.stringify(lines));
    } catch (err) {
      // Quota exceeded: drop oldest half and retry once; keep running either way.
      lines = lines.slice(Math.floor(lines.length / 2));
      try {
        sessionStorage.setItem(LOG_STORAGE_KEY, JSON.stringify(lines));
      } catch (err2) {
        logStatusEl.textContent = 'sessionStorage unavailable; log kept in memory only';
      }
    }
  }

  function appendLine(direction, detail) {
    const now = new Date().toISOString();
    const line = String(nextSeq++).padStart(4, '0') + ' ' + now + ' [' + direction + '] ' + detail;
    lines.push(line);
    let totalChars = lines.reduce(function (sum, l) { return sum + l.length + 1; }, 0);
    while (
      lines.length > MAX_LOG_LINES ||
      (totalChars > MAX_LOG_CHARS && lines.length > 1)
    ) {
      const removed = lines.shift();
      totalChars -= removed.length + 1;
    }
    renderLog();
    persistLog();
  }

  function describeData(data) {
    if (typeof data === 'string') {
      return data;
    }
    try {
      return 'non-string data (' + typeof data + '): ' + JSON.stringify(data);
    } catch (err) {
      return 'non-string unserializable data (' + typeof data + ')';
    }
  }

  // Restore pre-reload log before attaching message listener so reload checks
  // show the pre-reload save and post-reload load together.
  try {
    const saved = sessionStorage.getItem(LOG_STORAGE_KEY);
    if (saved) {
      const parsed = JSON.parse(saved);
      if (Array.isArray(parsed)) {
        lines = parsed.filter(function (item) { return typeof item === 'string'; });
      }
    }
  } catch (err) {
    lines = [];
  }
  appendLine('local', '=== host page loaded origin=' + window.location.origin + ' ===');
  renderLog();

  function postToDrawio(obj, label) {
    const payload = JSON.stringify(obj);
    if (!iframe.contentWindow) {
      appendLine('error', 'iframe.contentWindow unavailable; could not send ' + payload);
      return false;
    }
    // Exact targetOrigin, never "*". Payload never contains the API token.
    iframe.contentWindow.postMessage(payload, VENDOR_ORIGIN);
    appendLine('out', 'targetOrigin=' + VENDOR_ORIGIN + (label ? ' (' + label + ')' : '') + ' data=' + payload);
    return true;
  }

  async function apiPost(endpoint, bodyObj) {
    const resp = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        [TOKEN_HEADER]: token,
      },
      body: JSON.stringify(bodyObj),
      credentials: 'omit',
      cache: 'no-store',
      redirect: 'error',
    });
    let parsed = null;
    const text = await resp.text();
    try {
      parsed = JSON.parse(text);
    } catch (err) {
      throw new Error(endpoint + ' returned non-JSON body (HTTP ' + resp.status + ')');
    }
    if (!resp.ok) {
      const msg = parsed && parsed.error ? parsed.error : text;
      throw new Error(endpoint + ' failed with HTTP ' + resp.status + ': ' + msg);
    }
    return parsed;
  }

  async function loadDiagram() {
    setStatus('Loading sample from server (POST /api/load)…');
    appendLine('local', 'calling POST /api/load');
    try {
      const body = await apiPost('/api/load', {});
      if (!body || typeof body.xml !== 'string') {
        throw new Error('/api/load response did not contain string xml');
      }
      const sent = postToDrawio({ action: 'load', xml: body.xml }, 'initial load from server');
      if (sent) {
        setStatus('Sent action=load to Draw.io (' + body.xml.length + ' XML chars); waiting for event=load…');
      }
    } catch (err) {
      appendLine('error', 'load failed: ' + (err && err.message ? err.message : String(err)));
      setStatus('Load failed: ' + (err && err.message ? err.message : String(err)));
    }
  }

  async function saveDiagram(xml) {
    if (saveInFlight) {
      appendLine('local', 'save already in flight; still acknowledging latest save request sequentially');
    }
    saveInFlight = true;
    setStatus('Saving diagram via POST /api/save (modified stays true until write succeeds)…');
    postToDrawio({ action: 'status', message: 'Saving...' }, 'save started');
    appendLine('local', 'calling POST /api/save (' + xml.length + ' XML chars)');

    try {
      const body = await apiPost('/api/save', { xml: xml });
      if (!body || body.ok !== true) {
        throw new Error('/api/save returned HTTP 200 without ok:true');
      }
      appendLine('local', '/api/save succeeded (ok:true); sending Draw.io status ack Saved + modified:false');
      // Ack only after the write succeeded. Sets Draw.io status text and editor.modified=false.
      postToDrawio({ action: 'status', message: 'Saved', modified: false }, 'save ack after successful write');
      setStatus('Saved to tmp/sample.drawio on server (' + (body.bytes || xml.length) + ' bytes). Draw.io told modified=false.');
    } catch (err) {
      const msg = err && err.message ? err.message : String(err);
      appendLine('error', '/api/save FAILED: ' + msg + '; sending status without clearing modified');
      // Failure: keep modified=true. No "Saved" status is sent.
      postToDrawio({ action: 'status', message: 'Save failed - not saved', modified: true }, 'save failure');
      setStatus('Save FAILED (file not saved by this request; Draw.io still marked modified): ' + msg);
    } finally {
      saveInFlight = false;
    }
  }

  function handleAcceptedMessage(rawData) {
    if (typeof rawData !== 'string') {
      appendLine('local', 'accepted source+origin but event.data was not a string; ignored');
      return;
    }
    let msg;
    try {
      msg = JSON.parse(rawData);
    } catch (err) {
      appendLine('local', 'accepted message was not valid JSON; ignored');
      return;
    }
    if (!msg || typeof msg !== 'object') {
      appendLine('local', 'accepted JSON was not an object; ignored');
      return;
    }

    switch (msg.event) {
      case 'init':
        if (!loadStarted) {
          loadStarted = true;
          appendLine('local', 'first event=init accepted; starting load');
          loadDiagram();
        } else {
          appendLine('local', 'duplicate event=init ignored (load already started; avoiding overwrite of edits)');
        }
        break;

      case 'load':
        setStatus('Draw.io reported event=load (diagram loaded in iframe). Edit it, then press Save inside Draw.io or Ctrl+S.');
        break;

      case 'save':
        if (typeof msg.xml !== 'string') {
          appendLine('error', 'event=save had non-string xml; refusing to save');
          setStatus('Save refused: event=save had non-string xml.');
          postToDrawio({ action: 'status', message: 'Save failed - invalid XML payload', modified: true }, 'save failure');
          return;
        }
        saveDiagram(msg.xml);
        break;

      case 'exit':
        appendLine('local', 'event=exit received; host takes no exit action (page stays open)');
        setStatus('Draw.io sent event=exit (host ignores exit in this experiment).');
        break;

      case 'openLink':
      case 'open':
        appendLine('local', msg.event + ' received; host ignores it (no external navigation allowed)');
        break;

      default:
        // Already logged verbatim above; no action required for size/other events.
        break;
    }
  }

  // Attach listener BEFORE setting iframe.src so no early init message can be missed.
  window.addEventListener('message', function (event) {
    const sourceOk = event.source === iframe.contentWindow;
    const originOk = event.origin === VENDOR_ORIGIN;

    if (!originOk || !sourceOk) {
      const reasons = [];
      if (!originOk) reasons.push('origin ' + event.origin + ' != ' + VENDOR_ORIGIN);
      if (!sourceOk) reasons.push('source is not iframe.contentWindow');
      appendLine('rejected', reasons.join('; ') + ' data=' + describeData(event.data));
      return;
    }

    appendLine('in', 'origin=' + event.origin + ' sourceOk=true data=' + describeData(event.data));
    handleAcceptedMessage(event.data);
  });

  requestSaveBtn.addEventListener('click', function () {
    appendLine('local', 'Request save button clicked; sending invokeAction save');
    postToDrawio({ action: 'invokeAction', actionName: 'save' }, 'button-triggered save');
  });

  copyBtn.addEventListener('click', async function () {
    const text = logEl.textContent || '';
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.select();
        const ok = document.execCommand('copy');
        document.body.removeChild(ta);
        if (!ok) throw new Error('execCommand copy returned false');
      }
      logStatusEl.textContent = 'Log copied (' + lines.length + ' lines)';
    } catch (err) {
      logStatusEl.textContent = 'Copy failed; select the log text manually: ' + (err && err.message ? err.message : String(err));
    }
  });

  clearBtn.addEventListener('click', function () {
    lines = [];
    try {
      sessionStorage.removeItem(LOG_STORAGE_KEY);
    } catch (err) {
      // ignore
    }
    renderLog();
    logStatusEl.textContent = 'Log cleared';
    appendLine('local', '=== log cleared by user ===');
  });

  if (window.location.origin !== EXPECTED_HOST_ORIGIN) {
    setStatus('Refusing to run: expected origin ' + EXPECTED_HOST_ORIGIN + ' but page origin is ' + window.location.origin);
    appendLine('error', 'wrong host origin ' + window.location.origin + '; iframe not started');
    return;
  }

  const token = new URLSearchParams(window.location.search).get('token');
  if (!token) {
    setStatus('Missing ?token=... in page URL. Open the exact URL printed by server.py (a token is generated per server run).');
    appendLine('error', 'no token query parameter; iframe not started');
    return;
  }

  appendLine('local', 'starting iframe at ' + IFRAME_URL);
  setStatus('Starting Draw.io iframe from vendor origin ' + VENDOR_ORIGIN + '…');
  iframe.src = IFRAME_URL;
})();
