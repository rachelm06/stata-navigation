import { useState, useRef } from "react";

import locations from "../destinations.json";

const ARROW_MAP = {
  "continue forward": "↑",
  "turn slightly right": "↗",
  "turn right": "→",
  "turn sharp right": "↘",
  "turn around": "↓",
  "turn sharp left": "↙",
  "turn left": "←",
  "turn slightly left": "↖",
};

const DESTINATIONS = Object.entries(locations)
  .map(([id, name]) => ({ id, name }))
  .sort((a, b) => a.name.localeCompare(b.name));

export default function StataNav() {
  const [view, setView] = useState("input");
  const [dest, setDest] = useState("");
  const [photo, setPhoto] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [step, setStep] = useState(0);
  const [error, setError] = useState(null);
  const fileRef = useRef(null);

  const onPhoto = (e) => {
    const f = e.target.files[0];
    if (!f) return;
    setPhoto(f);
    setPreview(URL.createObjectURL(f));
    setError(null);
  };

  const clearPhoto = () => {
    setPhoto(null);
    setPreview(null);
    if (fileRef.current) fileRef.current.value = "";
  };

  const go = async () => {
    if (!photo || !dest) return setError("Please select a destination and take a photo.");
    setView("loading");
    setError(null);
    try {
      const fd = new FormData();
      fd.append("photo", photo);
      fd.append("destination", dest);
      const r = await fetch("/api/navigate", {
        method: "POST", body: fd, signal: AbortSignal.timeout(90000),
      });
      const data = await r.json();
      if (!r.ok || data.error) {
        setError(data.error || "Navigation unavailable. Try again later.");
        setView("input");
        return;
      }
      if (data.directions?.destination !== locations[dest]) throw new Error();
      setResult(data);
    } catch {
      setError("Could not get directions. Please try again later.");
      setView("input");
      return;
    }
    setStep(0);
    setView("result");
  };

  const reset = () => {
    setView("input");
    setPhoto(null);
    setPreview(null);
    setResult(null);
    setStep(0);
    setError(null);
    setDest("");
    if (fileRef.current) fileRef.current.value = "";
  };

  const dirs = result?.directions;
  const steps = dirs?.steps || [];
  const cur = steps[step];
  const conf = result?.prediction?.confidence;

  return (
    <div style={{ minHeight: "100vh", background: "radial-gradient(ellipse at 30% 0%, #1a1028 0%, #0c0c14 60%)", fontFamily: "'DM Sans', system-ui, sans-serif", color: "#e0e0e0" }}>
      <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />

      {/* Header */}
      <header style={{ padding: "16px 20px", display: "flex", alignItems: "center", gap: 12, borderBottom: "1px solid rgba(255,255,255,0.07)", background: "rgba(0,0,0,0.3)", backdropFilter: "blur(12px)", position: "sticky", top: 0, zIndex: 10 }}>
        <div style={{ width: 34, height: 34, borderRadius: 9, background: "linear-gradient(135deg,#e63946,#f4845f)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 17, fontWeight: 800, color: "#fff" }}>S</div>
        <div>
          <div style={{ fontSize: 17, fontWeight: 700, color: "#fff", letterSpacing: -0.4 }}>StataNav</div>
          <div style={{ fontSize: 11, color: "#777" }}>MIT Stata Center</div>
        </div>
      </header>

      <main style={{ maxWidth: 460, margin: "0 auto", padding: "24px 16px 60px" }}>

        {/* ---- INPUT ---- */}
        {view === "input" && <>
          <Lbl>Where are you going?</Lbl>
          <select value={dest} onChange={e => setDest(e.target.value)} style={{ width: "100%", padding: "14px 16px", background: "rgba(255,255,255,0.035)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 12, color: "#fff", fontSize: 15, outline: "none", appearance: "none", cursor: "pointer", marginBottom: 22 }}>
            <option value="" style={{ background: "#0c0c14" }}>Select a destination...</option>
            {DESTINATIONS.map(d => <option key={d.id} value={d.id} style={{ background: "#0c0c14" }}>{d.name}</option>)}
          </select>

          <Lbl>Where are you now?</Lbl>
          <input type="file" accept="image/*" capture="environment" onChange={onPhoto} ref={fileRef} style={{ display: "none" }} />
          {!preview
            ? <div onClick={() => fileRef.current?.click()} style={{ border: "2px dashed rgba(255,255,255,0.1)", borderRadius: 16, padding: "44px 20px", textAlign: "center", cursor: "pointer", background: "rgba(255,255,255,0.02)", marginBottom: 24 }}>
                <div style={{ fontSize: 32, marginBottom: 6 }}>📷</div>
                <div style={{ fontSize: 14, color: "#777" }}>Tap to take or upload a photo</div>
              </div>
            : <div style={{ position: "relative", marginBottom: 24 }}>
                <img src={preview} alt="" style={{ width: "100%", borderRadius: 16, border: "1px solid rgba(255,255,255,0.07)" }} />
                <button onClick={clearPhoto} style={{ position: "absolute", top: 8, right: 8, width: 30, height: 30, borderRadius: "50%", background: "rgba(0,0,0,0.7)", border: "none", color: "#fff", fontSize: 14, cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center" }}>✕</button>
              </div>
          }

          <p style={{ fontSize: 13, color: "#bbb" }}>Your photo is sent to the server for location estimation. Check directions against building signs.</p>
          <button onClick={go} disabled={!photo || !dest} style={{ width: "100%", padding: 16, background: (!photo || !dest) ? "rgba(255,255,255,0.06)" : "linear-gradient(135deg,#e63946,#f4845f)", border: "none", borderRadius: 14, color: (!photo || !dest) ? "#444" : "#fff", fontSize: 16, fontWeight: 600, cursor: (!photo || !dest) ? "not-allowed" : "pointer", transition: "all 0.25s" }}>
            Get Directions
          </button>

          {error && <div style={{ marginTop: 14, padding: "12px 14px", background: "rgba(230,57,70,0.1)", border: "1px solid rgba(230,57,70,0.25)", borderRadius: 10, fontSize: 13, color: "#f4845f" }}>{error}</div>}
        </>}

        {/* ---- LOADING ---- */}
        {view === "loading" && <div style={{ textAlign: "center", paddingTop: 80 }}>
          <div style={{ width: 48, height: 48, margin: "0 auto 20px", border: "3px solid rgba(255,255,255,0.1)", borderTopColor: "#e63946", borderRadius: "50%", animation: "sp .8s linear infinite" }} />
          <style>{`@keyframes sp{to{transform:rotate(360deg)}}`}</style>
          <div style={{ fontSize: 16, fontWeight: 600, color: "#fff" }}>Finding your location...</div>
          <div style={{ fontSize: 13, color: "#777", marginTop: 6 }}>Analyzing your photo</div>
        </div>}

        {/* ---- DIRECTIONS ---- */}
        {view === "result" && dirs && <>

          {/* Destination */}
          <div style={{ background: "rgba(255,255,255,0.035)", borderRadius: 16, padding: "18px 20px", border: "1px solid rgba(255,255,255,0.07)", marginBottom: 16 }}>
            <div style={{ fontSize: 11, color: "#777", textTransform: "uppercase", letterSpacing: 1.2 }}>Navigating to</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: "#fff", marginTop: 4 }}>{dirs.destination}</div>
            <div style={{ fontSize: 12, color: "#777", marginTop: 4 }}>{dirs.total_steps} steps</div>
          </div>

          {/* Low confidence */}
          {conf != null && conf < 0.5 && <div style={{ padding: "11px 14px", marginBottom: 14, background: "rgba(255,193,7,0.08)", border: "1px solid rgba(255,193,7,0.2)", borderRadius: 10, fontSize: 13, color: "#ffc107" }}>📍 Location confidence is low. Try a clearer photo.</div>}

          {dirs.arrived && <p>{dirs.instruction}</p>}
          {cur && <div style={{ background: "linear-gradient(135deg,rgba(230,57,70,0.12),rgba(244,132,95,0.07))", border: "1px solid rgba(230,57,70,0.25)", borderRadius: 16, padding: "28px 20px", marginBottom: 14, textAlign: "center" }}>
            <div style={{ fontSize: 52, lineHeight: 1, marginBottom: 6 }}>{ARROW_MAP[cur.turn] || "📍"}</div>
            <div style={{ fontSize: 17, fontWeight: 600, color: "#fff", lineHeight: 1.5 }}>{cur.instruction}</div>
            <div style={{ fontSize: 12, color: "#777", marginTop: 10 }}>Step {step + 1} of {dirs.total_steps}</div>
          </div>}

          {/* Nav buttons */}
          <div style={{ display: "flex", gap: 8, marginBottom: 18 }}>
            <NB label="← Previous" off={step === 0} fn={() => setStep(s => Math.max(0, s - 1))} />
            <NB label="Next →" off={step >= steps.length - 1} fn={() => setStep(s => Math.min(steps.length - 1, s + 1))} />
          </div>

          {/* Step list */}
          <div style={{ background: "rgba(255,255,255,0.035)", borderRadius: 16, border: "1px solid rgba(255,255,255,0.07)", overflow: "hidden", marginBottom: 20 }}>
            <div style={{ padding: "12px 16px", borderBottom: "1px solid rgba(255,255,255,0.07)", fontSize: 11, fontWeight: 600, textTransform: "uppercase", letterSpacing: 1.2, color: "#777" }}>All Steps</div>
            {steps.map((s, i) => (
              <div key={i} onClick={() => setStep(i)} style={{ padding: "13px 16px", borderBottom: i < steps.length - 1 ? "1px solid rgba(255,255,255,0.03)" : "none", display: "flex", alignItems: "flex-start", gap: 12, cursor: "pointer", background: i === step ? "rgba(230,57,70,0.07)" : "transparent", transition: "background 0.15s" }}>
                <div style={{ width: 26, height: 26, borderRadius: "50%", flexShrink: 0, background: i === step ? "linear-gradient(135deg,#e63946,#f4845f)" : i < step ? "rgba(255,255,255,0.08)" : "rgba(255,255,255,0.04)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 11, fontWeight: 700, color: i === step ? "#fff" : "#777" }}>{i + 1}</div>
                <div style={{ fontSize: 13.5, lineHeight: 1.5, paddingTop: 2, color: i === step ? "#fff" : "#aaa" }}>
                  {s.instruction}
                  {s.floor_change && <span style={{ display: "inline-block", marginLeft: 8, padding: "1px 7px", borderRadius: 5, background: "rgba(244,132,95,0.12)", fontSize: 10, color: "#f4845f", fontWeight: 600 }}>{s.floor_change === "downstairs" ? "⬇ Stairs" : "⬆ Stairs"}</span>}
                </div>
              </div>
            ))}
          </div>

          <button onClick={reset} style={{ width: "100%", padding: 14, background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 12, color: "#999", fontSize: 14, cursor: "pointer" }}>Start Over</button>
        </>}
      </main>
    </div>
  );
}

function Lbl({ children }) {
  return <div style={{ fontSize: 11, fontWeight: 600, textTransform: "uppercase", letterSpacing: 1.4, color: "#777", marginBottom: 10 }}>{children}</div>;
}

function NB({ label, off, fn }) {
  return <button onClick={fn} disabled={off} style={{ flex: 1, padding: 12, background: off ? "rgba(255,255,255,0.03)" : "rgba(255,255,255,0.07)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 10, fontSize: 13, color: off ? "#444" : "#ccc", cursor: off ? "not-allowed" : "pointer" }}>{label}</button>;
}
